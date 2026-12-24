import asyncio
from typing import Dict, Iterator

import pytest

from tests.file_fake_server import FakeFileServer, Reply
from yandex_music import R128, Client, ClientAsync, FileDownloadInfo, FileInfoBatch, JSONType
from yandex_music.exceptions import SchemaMismatchError, YandexMusicError
from yandex_music.utils.decrypt import decrypt_track

KEY = '000102030405060708090a0b0c0d0e0f'
CONTENT = bytes(number % 251 for number in range(100_003))


@pytest.fixture
def server() -> Iterator[FakeFileServer]:
    fake_server = FakeFileServer(CONTENT)
    yield fake_server
    fake_server.stop()


@pytest.fixture
def data(server: FakeFileServer) -> Dict[str, JSONType]:
    return {
        'trackId': '12345',
        'quality': 'nq',
        'codec': 'aac-mp4',
        'bitrate': 192,
        'transport': 'raw',
        'gain': False,
        'urls': [f'{server.base_url}/first', f'{server.base_url}/second'],
        'r128': {'i': -9.5, 'tp': 0.25},
    }


def _parse(data: Dict[str, JSONType], client: Client) -> FileDownloadInfo:
    info = FileDownloadInfo.de_json(data, client)
    assert info is not None

    return info


def _encrypt(server: FakeFileServer, data: Dict[str, JSONType], transport: str) -> None:
    data['transport'] = transport
    if transport == 'encraw':
        _ = pytest.importorskip('cryptography.hazmat.primitives.ciphers')
        data['key'] = KEY
        server.content = decrypt_track(CONTENT, KEY)


class TestFileDownloadInfoV2:
    def test_only_urls(self, server: FakeFileServer, data: Dict[str, JSONType]) -> None:
        info = _parse(data, Client(strict=True))

        assert info.url == f'{server.base_url}/first'
        assert info.urls == data['urls']
        assert info.r128 == R128(-9.5, 0.25)

    def test_url_and_urls(self, server: FakeFileServer, data: Dict[str, JSONType]) -> None:
        data['url'] = f'{server.base_url}/main'
        info = _parse(data, Client(strict=True))

        assert info.url == f'{server.base_url}/main'
        assert info.urls == data['urls']

    @pytest.mark.parametrize('urls', [None, []])
    def test_without_links(self, data: Dict[str, JSONType], urls: JSONType) -> None:
        data['urls'] = urls
        info = _parse(data, Client())

        with pytest.raises(YandexMusicError, match='did not return links to the file of track 12345'):
            _ = info.stream()

        with pytest.raises(YandexMusicError, match='did not return links'):
            _ = info.download_bytes()

    def test_without_links_in_strict_mode(self, data: Dict[str, JSONType]) -> None:
        del data['urls']

        with pytest.raises(SchemaMismatchError):
            _ = _parse(data, Client(strict=True))

    def test_batch(self, server: FakeFileServer, data: Dict[str, JSONType]) -> None:
        batch = FileInfoBatch.de_json({'fileInfos': [data]}, Client())

        assert batch is not None
        assert batch.file_infos is not None
        assert batch.file_infos[0].download_bytes() == CONTENT
        assert server.file_paths == ['/first']

    def test_positional_arguments_order(self) -> None:
        client = Client()
        info = FileDownloadInfo('1', 'nq', 'mp3', 1, 'raw', 'url', ['url'], '2', True, KEY, client=client)

        assert info.key == KEY
        assert info.client is client
        assert info.r128 is None

    @pytest.mark.parametrize('transport', ['raw', 'encraw'])
    def test_download_and_stream(self, server: FakeFileServer, data: Dict[str, JSONType], transport: str) -> None:
        _encrypt(server, data, transport)
        info = _parse(data, Client())
        server.replies = [Reply(), Reply(status=404)]

        assert info.download_bytes() == CONTENT
        assert b''.join(info.stream(33_333)) == CONTENT[33_333:]
        assert info.get_size() == len(CONTENT)
        assert server.file_paths == ['/first', '/first', '/second', '/first']

    @pytest.mark.parametrize('transport', ['raw', 'encraw'])
    def test_download_and_stream_async(self, server: FakeFileServer, data: Dict[str, JSONType], transport: str) -> None:
        _ = pytest.importorskip('aiohttp')
        _encrypt(server, data, transport)
        info = FileDownloadInfo.de_json(data, ClientAsync())
        assert info is not None
        server.replies = [Reply(), Reply(status=404)]

        async def check() -> None:
            assert await info.download_bytes_async() == CONTENT
            assert b''.join([block async for block in info.stream_async(33_333)]) == CONTENT[33_333:]
            assert await info.get_size_async() == len(CONTENT)

        asyncio.run(check())
        assert server.file_paths == ['/first', '/first', '/second', '/first']
