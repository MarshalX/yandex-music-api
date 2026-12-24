"""Основа HTTP-клиентов: общие таймауты, заголовки, обработка ответов."""

import logging
from http import HTTPStatus
from typing import TYPE_CHECKING, Dict, NoReturn, Optional, TypeVar, Union, cast

from yandex_music.exceptions import (
    BadRequestError,
    NetworkError,
    NotFoundError,
    UnauthorizedError,
    YandexMusicError,
)
from yandex_music.utils.json_backend import JsonBackend, get_default_json_backend
from yandex_music.utils.normalize import _convert_camel_to_snake
from yandex_music.utils.response import Response

if TYPE_CHECKING:
    from yandex_music import ClientType


USER_AGENT = 'Yandex-Music-API'
HEADERS = {
    'X-Yandex-Music-Client': 'YandexMusicAndroid/24023621',
}
DEFAULT_TIMEOUT = 5

logging.getLogger('urllib3').setLevel(logging.WARNING)


class NoContent(bytes):
    """Класс, представляющий пустое тело ответа 204, в котором сервер намеренно не прислал данные."""


class DefaultTimeout:
    """Заглушка для установки времени ожидания по умолчанию."""


default_timeout = DefaultTimeout()
TimeoutType = Union[int, float, DefaultTimeout]
_KwargsT = TypeVar('_KwargsT', bound=Dict[str, object])


class RequestBase:
    """Базовый класс для выполнения запросов.

    Предоставляет общую логику для синхронного и асинхронного классов запросов:
    настройка заголовков, авторизация, парсинг ответов, нормализация ключей.

    Args:
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
        headers (:obj:`dict`, optional): Заголовки передаваемые с каждым запросом.
        proxy_url (:obj:`str`, optional): Прокси.
        json_backend (:obj:`yandex_music.utils.json_backend.JsonBackend`, optional): JSON библиотека.
            По умолчанию используется глобальная, см. :func:`yandex_music.utils.json_backend.get_default_json_backend`.
    """

    def __init__(
        self,
        client: Optional['ClientType'] = None,
        headers: Optional[Dict[str, str]] = None,
        proxy_url: Optional[str] = None,
        timeout: 'TimeoutType' = default_timeout,
        json_backend: Optional[JsonBackend] = None,
    ) -> None:
        self._json_backend = json_backend
        self.headers = headers if headers is not None and len(headers) > 0 else HEADERS.copy()

        self._timeout: Union[int, float] = DEFAULT_TIMEOUT
        self.set_timeout(timeout)

        if client is not None:
            self.client = self.set_and_return_client(client)

        # aiohttp
        self.proxy_url = proxy_url

        # requests
        self.proxies = {'http': proxy_url, 'https': proxy_url} if proxy_url is not None and proxy_url != '' else None

    @property
    def json_backend(self) -> JsonBackend:
        """:obj:`yandex_music.utils.json_backend.JsonBackend`: JSON библиотека для запросов и ответов."""
        if self._json_backend is not None:
            return self._json_backend
        return get_default_json_backend()

    @json_backend.setter
    def json_backend(self, backend: Optional[JsonBackend]) -> None:
        self._json_backend = backend

    def set_language(self, lang: str) -> None:
        """Добавляет заголовок языка для каждого запроса.

        Note:
            Возможные значения `lang`: en/uz/uk/us/ru/kk/hy.

        Args:
            lang (:obj:`str`): Язык.
        """
        self.headers.update({'Accept-Language': lang})

    def set_timeout(self, timeout: 'TimeoutType' = default_timeout) -> None:
        """Устанавливает время ожидания для всех запросов.

        Args:
            timeout (:obj:`int` | :obj:`float`): Время ожидания от сервера.
        """
        if isinstance(timeout, DefaultTimeout):
            self._timeout = DEFAULT_TIMEOUT
        else:
            self._timeout = timeout

    def set_authorization(self, token: str) -> None:
        """Добавляет заголовок авторизации для каждого запроса.

        Note:
            Используется при передаче своего экземпляра Request'a клиенту.

        Args:
            token (:obj:`str`): OAuth токен.
        """
        self.headers.update({'Authorization': f'OAuth {token}'})

    def set_and_return_client(self, client: 'ClientType') -> 'ClientType':
        """Принимает клиент и присваивает его текущему объекту. При наличии авторизации добавляет заголовок.

        Args:
            client (:obj:`yandex_music.Client`): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.Client`: Клиент Yandex Music.
        """
        self.client = client

        if self.client is not None and self.client.token is not None and self.client.token != '':
            self.set_authorization(self.client.token)

        return self.client

    @staticmethod
    def _convert_camel_to_snake(text: str) -> str:
        """Конвертация CamelCase в SnakeCase.

        Args:
            text (:obj:`str`): Название переменной в CamelCase.

        Returns:
            :obj:`str`: Название переменной в SnakeCase.
        """
        return _convert_camel_to_snake(text)

    def _parse(self, json_data: bytes) -> Optional[Response]:
        """Разбор ответа от API.

        Note:
            Если данные отсутствуют в ``result``, то переформировывает ответ используя данные из корня.
            Массив в корне ответа считается содержимым ``result``.

            Нормализация ключей выполняется лениво: здесь нормализуются только ключи верхнего уровня
            ответа и ключи ``result`` (если это словарь). Более глубокие уровни нормализуются
            в ``cleanup_data`` каждой конкретной модели.

        Args:
            json_data (:obj:`bytes`): Ответ от API.

        Returns:
            :obj:`yandex_music.utils.response.Response` | :obj:`None`: Ответ API или :obj:`None` для ответа 204.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        if isinstance(json_data, NoContent):
            return None

        try:
            data = self.json_backend.loads(json_data)
        except UnicodeDecodeError as e:
            logging.getLogger(__name__).debug('Logging raw invalid UTF-8 response:\n%r', json_data)
            raise YandexMusicError('Server response could not be decoded using UTF-8') from e
        except (AttributeError, ValueError) as e:
            raise YandexMusicError('Invalid server response') from e

        if isinstance(data, list):
            data = {'result': data}
        elif isinstance(data, dict) and data.get('result') is None:
            data = {'result': data, 'error': data.get('error'), 'errorDescription': data.get('errorDescription')}

        return Response.de_json(data, self.client)

    def _get_timeout(self, timeout: 'TimeoutType') -> Union[int, float]:
        """Определение времени ожидания для запроса.

        Args:
            timeout (:obj:`int` | :obj:`float`): Переданное время ожидания.

        Returns:
            :obj:`int` | :obj:`float`: Переданное время ожидания или значение клиента.
        """
        if isinstance(timeout, DefaultTimeout):
            return self._timeout

        return timeout

    @staticmethod
    def _get_range_headers(start: int) -> Dict[str, str]:
        """Заголовки запроса файла с указанного байта.

        Note:
            Сжатие отключено, чтобы номера байтов относились к самому файлу.

        Args:
            start (:obj:`int`): Номер первого байта.

        Returns:
            :obj:`dict`: Заголовки запроса.
        """
        return {'User-Agent': USER_AGENT, 'Range': f'bytes={start}-', 'Accept-Encoding': 'identity'}

    def _prepare_kwargs(self, kwargs: _KwargsT) -> _KwargsT:
        """Подготовка аргументов для запроса.

        Note:
            Тело из ``json`` сериализуется через :attr:`json_backend` и передаётся в ``data``.

        Args:
            kwargs: Ключевые аргументы запроса.

        Returns:
            :obj:`dict`: Подготовленные аргументы.
        """
        default_headers: Dict[str, str] = {}
        headers = cast('Dict[str, str]', kwargs.setdefault('headers', default_headers))
        headers['User-Agent'] = USER_AGENT

        if isinstance(kwargs['timeout'], DefaultTimeout):
            kwargs['timeout'] = self._timeout

        body = kwargs.pop('json', None)
        if body is not None:
            if kwargs.get('data') is not None:
                raise ValueError('data and json parameters can not be used at the same time')
            kwargs['data'] = self.json_backend.dumps(body).encode('UTF-8')
            kwargs['headers'] = {**headers, 'Content-Type': 'application/json'}

        return kwargs

    def _handle_error_response(self, status_code: int, content: bytes) -> 'NoReturn':
        """Обработка ошибочного ответа от API.

        Args:
            status_code (:obj:`int`): HTTP статус код.
            content (:obj:`bytes`): Тело ответа.

        Raises:
            :class:`yandex_music.exceptions.UnauthorizedError`: При невалидном токене.
            :class:`yandex_music.exceptions.BadRequestError`: При неправильном запросе.
            :class:`yandex_music.exceptions.NotFoundError`: При отсутствии ресурса.
            :class:`yandex_music.exceptions.NetworkError`: При проблемах с сетью.
        """
        message = 'Unknown error' if len(content) > 0 else 'Unknown HTTPError'
        try:
            parse = self._parse(content)
            if parse is not None and (parse.error is not None or not isinstance(parse.result, list)):
                message = parse.get_error()
        except YandexMusicError:
            message = 'Unknown HTTPError'

        if status_code in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN):
            raise UnauthorizedError(message)
        if status_code == HTTPStatus.BAD_REQUEST:
            raise BadRequestError(message)
        if status_code == HTTPStatus.NOT_FOUND:
            raise NotFoundError(message)
        if status_code in (HTTPStatus.CONFLICT, HTTPStatus.REQUEST_ENTITY_TOO_LARGE):
            raise NetworkError(message)

        if status_code == HTTPStatus.BAD_GATEWAY:
            raise NetworkError('Bad Gateway')

        raise NetworkError(f'{message} ({status_code}): {content}')
