"""Ответы API без сети для проверки сборщика очередей, продолжения волны и репортёра."""

import json
from dataclasses import dataclass
from typing import Dict, List, Optional, Union

from typing_extensions import override

from yandex_music import Client, ClientAsync, JSONType
from yandex_music.exceptions import NotFoundError
from yandex_music.utils.request import Request
from yandex_music.utils.request_async import Request as RequestAsync

BASE_URL = 'https://fake.invalid'


@dataclass(frozen=True)
class ApiCall:
    """Запрос, полученный вместо сервера."""

    method: str
    path: str
    params: Dict[object, object]
    body: Dict[object, object]


class FakeApi:
    """Отвечает на запросы по пути. Список ответов расходуется по одному, последний повторяется."""

    def __init__(self) -> None:
        self.replies: Dict[str, List[Union[JSONType, Exception]]] = {}
        self.calls: List[ApiCall] = []

    @property
    def paths(self) -> List[str]:
        return [call.path for call in self.calls]

    def reply(self, path: str, *replies: Union[JSONType, Exception]) -> None:
        self.replies[path] = list(replies)

    def get_calls(self, path: str) -> List[ApiCall]:
        return [call for call in self.calls if call.path == path]

    def handle(self, method: object, url: object, kwargs: Dict[str, object]) -> bytes:
        path = str(url)[len(BASE_URL) :]
        body = kwargs.get('json') if kwargs.get('json') is not None else kwargs.get('data')
        self.calls.append(ApiCall(str(method), path, _to_dict(kwargs.get('params')), _to_dict(body)))

        replies = self.replies.get(path)
        if replies is None:
            raise NotFoundError(path)

        reply = replies.pop(0) if len(replies) > 1 else replies[0]
        if isinstance(reply, Exception):
            raise reply

        return json.dumps({'result': reply}).encode()

    def make_client(self) -> Client:
        return Client(base_url=BASE_URL, request=_FakeRequest(self))

    def make_client_async(self) -> ClientAsync:
        return ClientAsync(base_url=BASE_URL, request=_FakeRequestAsync(self))


def _to_dict(value: object) -> Dict[object, object]:
    return dict(value) if isinstance(value, dict) else {}


class _FakeRequest(Request):
    def __init__(self, api: FakeApi) -> None:
        super().__init__()
        self._api = api

    @override
    def _request_wrapper(self, *args: object, **kwargs: object) -> bytes:
        return self._api.handle(args[0], args[1], kwargs)


class _FakeRequestAsync(RequestAsync):
    def __init__(self, api: FakeApi) -> None:
        super().__init__()
        self._api = api

    @override
    async def _request_wrapper(self, *args: object, **kwargs: object) -> bytes:
        return self._api.handle(args[0], args[1], kwargs)


def make_track(
    track_id: Union[str, int],
    album_id: Optional[int] = 500,
    available: bool = True,
    remember_position: bool = False,
) -> Dict[str, JSONType]:
    return {
        'id': str(track_id),
        'title': f'Track {track_id}',
        'available': available,
        'durationMs': 180000,
        'rememberPosition': remember_position,
        'albums': [{'id': album_id}] if album_id is not None else [],
    }


def make_sequence(*track_ids: Union[str, int]) -> List[JSONType]:
    return [{'type': 'track', 'liked': False, 'track': make_track(track_id)} for track_id in track_ids]
