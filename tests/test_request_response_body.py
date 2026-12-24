import asyncio
from http import HTTPStatus
from typing import Callable
from unittest.mock import AsyncMock, Mock, patch

import pytest

from yandex_music import Client, ClientAsync
from yandex_music.exceptions import NetworkError, YandexMusicError
from yandex_music.utils.request import Request

PostBody = Callable[[HTTPStatus, bytes, bool], object]

URL = 'https://example.com/fake'
ROOT_LIST_BODY = b'[{"fakeKey": 1}, {"fakeKey": 2}]'
ROOT_LIST = [{'fakeKey': 1}, {'fakeKey': 2}]


def get_sync(status: HTTPStatus, body: bytes) -> object:
    response = Mock(status_code=status, content=body)

    with patch('requests.request', return_value=response):
        return Client().request.get(URL)


def get_async(status: HTTPStatus, body: bytes) -> object:
    _ = pytest.importorskip('aiohttp')
    response = Mock(status=status)
    response.content.read = AsyncMock(return_value=body)
    context = Mock(__aenter__=AsyncMock(return_value=response), __aexit__=AsyncMock(return_value=None))

    with patch('aiohttp.request', return_value=context):
        return asyncio.run(ClientAsync().request.get(URL))


def post_sync(status: HTTPStatus, body: bytes, allow_empty: bool) -> object:
    response = Mock(status_code=status, content=body)

    with patch('requests.request', return_value=response):
        return Client().request.post(URL, allow_empty=allow_empty)


def post_async(status: HTTPStatus, body: bytes, allow_empty: bool) -> object:
    _ = pytest.importorskip('aiohttp')
    response = Mock(status=status)
    response.content.read = AsyncMock(return_value=body)
    context = Mock(__aenter__=AsyncMock(return_value=response), __aexit__=AsyncMock(return_value=None))

    with patch('aiohttp.request', return_value=context):
        return asyncio.run(ClientAsync().request.post(URL, allow_empty=allow_empty))


@pytest.mark.parametrize('post', [post_sync, post_async])
class TestAllowEmpty:
    def test_empty_body_is_none(self, post: PostBody) -> None:
        assert post(HTTPStatus.OK, b'', True) is None

    def test_empty_body_is_error_by_default(self, post: PostBody) -> None:
        with pytest.raises(YandexMusicError, match='Invalid server response'):
            _ = post(HTTPStatus.OK, b'', False)

    def test_filled_body_is_result(self, post: PostBody) -> None:
        assert post(HTTPStatus.OK, b'{"result": {"fakeKey": 1}}', True) == {'fakeKey': 1}

    def test_error_status_is_error(self, post: PostBody) -> None:
        with pytest.raises(NetworkError):
            _ = post(HTTPStatus.BAD_GATEWAY, b'', True)


class TestResponseBody:
    def test_no_content_is_none(self) -> None:
        assert get_sync(HTTPStatus.NO_CONTENT, b'') is None
        assert get_async(HTTPStatus.NO_CONTENT, b'') is None

    def test_empty_body_is_error(self) -> None:
        with pytest.raises(YandexMusicError, match='Invalid server response'):
            _ = get_sync(HTTPStatus.OK, b'')

        with pytest.raises(YandexMusicError, match='Invalid server response'):
            _ = get_async(HTTPStatus.OK, b'')

    def test_no_content_of_file_is_empty(self) -> None:
        with patch('requests.request', return_value=Mock(status_code=HTTPStatus.NO_CONTENT, content=b'')):
            assert Client().request.retrieve(URL) == b''

    def test_root_list_is_result(self) -> None:
        assert get_sync(HTTPStatus.OK, ROOT_LIST_BODY) == ROOT_LIST
        assert get_async(HTTPStatus.OK, ROOT_LIST_BODY) == ROOT_LIST

    def test_empty_error_keeps_message(self) -> None:
        with pytest.raises(NetworkError, match='Unknown HTTPError'):
            Request()._handle_error_response(HTTPStatus.CONFLICT, b'')

    @pytest.mark.parametrize('body', [b'[]', ROOT_LIST_BODY])
    def test_root_list_error_keeps_message(self, body: bytes) -> None:
        with pytest.raises(NetworkError, match=r'^Unknown error$'):
            _ = get_sync(HTTPStatus.CONFLICT, body)

        with pytest.raises(NetworkError, match=r'^Unknown error$'):
            _ = get_async(HTTPStatus.CONFLICT, body)

    def test_error_code_with_list_result(self) -> None:
        with pytest.raises(NetworkError, match=r'^fake-error $'):
            _ = get_sync(HTTPStatus.CONFLICT, b'{"result": [1], "error": "fake-error"}')
