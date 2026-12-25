"""Вызов методов клиента без сети: запись запроса и подстановка ответа."""

import dataclasses
import inspect
from typing import Any, Dict, List, Optional

from typing_extensions import override

from openapi_generator import facts
from openapi_generator.method import Method
from openapi_generator.placeholders import alternatives, zip_longest
from yandex_music import ClientAsync
from yandex_music.exceptions import YandexMusicError
from yandex_music.utils.request_async import Request

_CLIENT_PACKAGE = 'yandex_music._client_async'


@dataclasses.dataclass
class Call:
    """Запрос, который отправила бы библиотека."""

    http_method: str
    url: str
    headers: Dict[str, str]
    params: Dict[str, Any] = dataclasses.field(default_factory=dict)
    form: Dict[str, Any] = dataclasses.field(default_factory=dict)
    json: Any = None
    file_field: Optional[str] = None
    allow_empty: bool = False


class ProbeResult(Dict[str, Any]):
    """Словарь вместо ответа API, который запоминает, какие ключи читает метод клиента."""

    def __init__(self, value: Any) -> None:
        """Создаёт ответ, который на любой ключ возвращает одно значение."""
        super().__init__(probe=value)
        self.value = value
        self.keys_read: List[str] = []

    def _remember(self, key: str) -> bool:
        """Запоминает ключ, если его читает сам метод клиента, а не модель."""
        frame = inspect.currentframe()
        caller = frame.f_back.f_back if frame is not None and frame.f_back is not None else None
        if caller is None or not str(caller.f_globals['__name__']).startswith(_CLIENT_PACKAGE):
            return False
        if key not in self.keys_read:
            self.keys_read.append(key)
        return True

    @override
    def get(self, key: str, default: Any = None) -> Any:
        return self.value if self._remember(key) else super().get(key, default)

    @override
    def __contains__(self, key: object) -> bool:
        return self._remember(str(key)) or super().__contains__(key)


class RecordingRequest(Request):
    """Request, который записывает запросы и возвращает заранее заданный результат."""

    def __init__(self) -> None:
        """Создаёт Request без записанных запросов."""
        super().__init__()
        self.calls: List[Call] = []
        self.result: Any = None

    def _record(self, http_method: str, url: str, headers: Optional[Dict[str, str]] = None, **fields: Any) -> Any:
        merged = {**self.headers, **(headers if headers is not None else {})}
        self.calls.append(Call(http_method, url, merged, **fields))
        return self.result

    @override
    async def get(self, url: str, params: Optional[Dict[str, Any]] = None, *_: Any, **kwargs: Any) -> Any:
        return self._record('get', url, kwargs.get('headers'), params=params if params is not None else {})

    @override
    async def post(self, url: str, data: Any = None, *_: Any, allow_empty: bool = False, **kwargs: Any) -> Any:
        json = kwargs.get('json')
        if isinstance(data, str):
            json = self.json_backend.loads(data.encode()) if data.startswith(('{', '[')) else None
        return self._record(
            'post',
            url,
            kwargs.get('headers'),
            params=kwargs.get('params', {}),
            form=data if isinstance(data, dict) else {},
            json=json,
            allow_empty=allow_empty,
        )

    @override
    async def put(self, url: str, json: Any = None, *_: Any, **kwargs: Any) -> Any:
        return self._record('put', url, kwargs.get('headers'), params=kwargs.get('params', {}), json=json)

    @override
    async def delete(self, url: str, json: Any = None, *_: Any, **kwargs: Any) -> Any:
        return self._record('delete', url, kwargs.get('headers'), params=kwargs.get('params', {}), json=json)

    @override
    async def upload(self, url: str, field: str, *_: Any, **kwargs: Any) -> Any:
        return self._record('post', url, kwargs.get('headers'), file_field=field)


@dataclasses.dataclass
class Recording:
    """Запрос одного вызова метода и то, что метод вернул."""

    call: Call
    returned: Any
    arguments: Dict[str, Any]


class Recorder:
    """Вызывает методы клиента с разными наборами аргументов."""

    def __init__(self) -> None:
        """Создаёт клиент, который не обращается к сети."""
        self.request = RecordingRequest()
        self.client = ClientAsync(request=self.request, on_schema_mismatch=lambda _: None)
        self._headers = dict(self.request.headers)

    async def run(self, method: Method, arguments: Dict[str, Any], result: Any = None) -> Optional[Recording]:
        """Один вызов метода. Возвращает None, если метод не принял такие аргументы."""
        self.request.calls.clear()
        self.request.headers = dict(self._headers)
        self.request.result = result
        self.client.account_uid = method.placeholders.create(int, 'user_id')

        returned: Any = None
        try:
            returned = await method.func(**arguments)
        except (AttributeError, KeyError, TypeError, ValueError, YandexMusicError):
            if len(self.request.calls) == 0:
                return None
        if len(self.request.calls) == 0:
            raise RuntimeError(f'{method.name}: метод не отправил запрос')
        return Recording(self.request.calls[0], returned, arguments)

    @staticmethod
    def _create(method: Method, argument: str, type_: Any) -> Any:
        value = method.placeholders.create(type_, argument)
        prefix = facts.ARGUMENT_PREFIXES.get((method.name, argument), '')
        return prefix + value if isinstance(value, str) else value

    async def with_all_arguments(self, method: Method) -> List[Recording]:
        """Вызовы со всеми аргументами: по одному на каждый вариант типа каждого аргумента."""
        options = {name: alternatives(method.hints[name]) for name in method.defaults}
        first = await self._first_accepted(method, options)
        recordings = [first]
        for name, types in options.items():
            for type_ in types:
                arguments = {**first.arguments, name: self._create(method, name, type_)}
                recording = await self.run(method, arguments)
                if recording is not None:
                    recordings.append(recording)
        return recordings

    async def _first_accepted(self, method: Method, options: Dict[str, List[Any]]) -> Recording:
        """Первый набор типов, который метод принимает: часть методов приводит аргументы к int."""
        for types in zip_longest(list(options.values())):
            arguments = {name: self._create(method, name, type_) for name, type_ in zip(options, types)}
            recording = await self.run(method, arguments)
            if recording is not None:
                return recording
        raise RuntimeError(f'{method.name}: ни один вариант аргументов не подошёл')

    async def with_omitted_arguments(self, method: Method, base: Dict[str, Any]) -> List[Recording]:
        """Вызовы только с обязательными аргументами и без каждого необязательного по очереди."""
        optional = [name for name in base if name not in method.required]
        subsets = [{name: base[name] for name in method.required}]
        subsets += [{name: value for name, value in base.items() if name != omitted} for omitted in optional]
        recordings = [await self.run(method, subset) for subset in subsets]
        return [recording for recording in recordings if recording is not None]
