import asyncio
import socket
import sys
from typing import Callable, Iterator, List, Tuple, Type

import pytest
from urllib3 import HTTPResponse

from tests.file_fake_server import FakeFileServer, Reply
from yandex_music import Client, ClientAsync, FileDownloadInfo
from yandex_music.exceptions import (
    BadRequestError,
    NetworkError,
    NotFoundError,
    TimedOutError,
    UnauthorizedError,
    YandexMusicError,
)
from yandex_music.utils.decrypt import TrackDecryptor, decrypt_track
from yandex_music.utils.range_response import BLOCK_SIZE
from yandex_music.utils.request import Request
from yandex_music.utils.request_async import Request as RequestAsync

KEY = '000102030405060708090a0b0c0d0e0f'
RENEWED_KEY = '0f0e0d0c0b0a09080706050403020100'
CONTENT = b''.join(number.to_bytes(4, 'big') for number in range(75_002))[:300_007]

ReadFile = Callable[[FileDownloadInfo, int], bytes]


def _collect_sync(info: FileDownloadInfo, start: int) -> bytes:
    return b''.join(info.stream(start))


def _collect_async(info: FileDownloadInfo, start: int) -> bytes:
    async def collect() -> bytes:
        return b''.join([block async for block in info.stream_async(start)])

    return asyncio.run(collect())


@pytest.fixture(autouse=True)
def _no_retry_delays(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr('yandex_music.utils.file_stream.RETRY_DELAYS', (0.0, 0.0, 0.0))


@pytest.fixture
def server() -> Iterator[FakeFileServer]:
    fake_server = FakeFileServer(CONTENT)
    yield fake_server
    fake_server.stop()


@pytest.fixture(params=['sync', 'async'])
def is_async(request: pytest.FixtureRequest) -> bool:
    if request.param == 'async':
        _ = pytest.importorskip('aiohttp')

    return bool(request.param == 'async')


@pytest.fixture
def read_file(is_async: bool) -> ReadFile:
    return _collect_async if is_async else _collect_sync


@pytest.fixture
def info(server: FakeFileServer, is_async: bool) -> FileDownloadInfo:
    return _make_info(server, is_async)


def _make_info(
    server: FakeFileServer, is_async: bool, transport: str = 'raw', timeout: float = 5, path: str = 'file'
) -> FileDownloadInfo:
    client = ClientAsync(base_url=server.base_url) if is_async else Client(base_url=server.base_url)
    client.request.set_timeout(timeout)
    urls = [f'{server.base_url}/{path}', f'{server.base_url}/{path}-mirror']

    return FileDownloadInfo(
        '12345',
        'nq',
        'aac-mp4',
        192,
        transport,
        urls[0],
        urls,
        key=KEY if transport == 'encraw' else None,
        client=client,
    )


def _rejections(*statuses: int) -> List[Reply]:
    return [Reply(status=status) for status in statuses]


def _set_renewed_link(server: FakeFileServer, bitrate: int = 192, transport: str = 'raw') -> None:
    url = f'{server.base_url}/renewed'
    server.file_info = {
        'trackId': '12345',
        'quality': 'nq',
        'codec': 'aac-mp4',
        'bitrate': bitrate,
        'transport': transport,
        'url': url,
        'urls': [url],
    }
    if transport == 'encraw':
        server.file_info['key'] = RENEWED_KEY


class TestFileStream:
    def test_reads_whole_file(self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile) -> None:
        assert read_file(info, 0) == CONTENT
        assert server.ranges == ['bytes=0-']

    @pytest.mark.parametrize('start', [1, 15, 16, 17, 100_003, len(CONTENT) - 1])
    def test_reads_from_middle(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile, start: int
    ) -> None:
        assert read_file(info, start) == CONTENT[start:]
        assert server.ranges == [f'bytes={start}-']

    @pytest.mark.parametrize('start', [len(CONTENT), len(CONTENT) + 100])
    def test_start_after_end_is_empty(self, info: FileDownloadInfo, read_file: ReadFile, start: int) -> None:
        assert read_file(info, start) == b''

    def test_negative_start(self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool) -> None:
        with pytest.raises(ValueError, match='negative'):
            _ = info.stream_async(-1) if is_async else info.stream(-1)

        assert server.ranges == []

    def test_block_size_is_limited(self, server: FakeFileServer) -> None:
        sizes = [len(block) for block in _make_info(server, is_async=False).stream()]

        assert max(sizes) <= BLOCK_SIZE
        assert min(sizes) > 0

    def test_does_not_send_token(self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile) -> None:
        assert isinstance(info.client, (Client, ClientAsync))
        info.client.request.set_authorization('fake-token')

        _ = read_file(info, 0)

        assert 'Authorization' not in server.file_headers[0]
        assert server.file_headers[0]['Accept-Encoding'] == 'identity'

    def test_full_response_is_rejected(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        server.replies = [Reply(status=200)]

        with pytest.raises(YandexMusicError, match='expected status 206, got 200'):
            _ = read_file(info, 100)

        assert len(server.ranges) == 1

    @pytest.mark.parametrize(
        'reply',
        [
            Reply(without_content_range=True),
            Reply(content_range='bytes 0-99/100'),
            Reply(content_range='bytes 100-300006/*'),
            Reply(content_range='fake'),
        ],
    )
    def test_wrong_content_range_is_rejected(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile, reply: Reply
    ) -> None:
        server.replies = [reply]

        with pytest.raises(YandexMusicError, match='Unexpected Content-Range'):
            _ = read_file(info, 100)

    def test_resumes_after_disconnect(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        server.replies = [Reply(cut_after=BLOCK_SIZE + 777), Reply(cut_after=BLOCK_SIZE + 5)]

        assert read_file(info, 3) == CONTENT[3:]

        assert len(server.ranges) == 3
        assert server.ranges[0] == 'bytes=3-'
        assert server.ranges[1] != server.ranges[0]

    def test_attempts_are_limited(self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile) -> None:
        server.replies = [Reply(cut_after=0) for _ in range(10)]

        with pytest.raises(NetworkError):
            _ = read_file(info, 0)

        assert server.file_paths == ['/file', '/file-mirror', '/file', '/file-mirror']

    def test_progress_resets_attempts(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        server.replies = [
            *[Reply(status=503) for _ in range(3)],
            Reply(cut_after=BLOCK_SIZE + 1),
            *[Reply(status=429) for _ in range(2)],
        ]

        assert read_file(info, 0) == CONTENT

    @pytest.mark.parametrize('status', [401, 403])
    def test_expired_link_is_renewed(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile, status: int
    ) -> None:
        _set_renewed_link(server)
        server.replies = [Reply(cut_after=BLOCK_SIZE + 10), Reply(status=status), Reply(status=status)]
        old_url = info.url

        assert read_file(info, 0) == CONTENT

        assert server.file_paths == ['/file', '/file-mirror', '/file', '/renewed']
        assert server.ranges[1:] == [f'bytes={BLOCK_SIZE + 10}-'] * 3
        assert len(server.file_info_paths) == 1
        assert 'trackId=12345&quality=nq&codecs=aac-mp4&transports=raw' in server.file_info_paths[0]
        assert info.url == old_url

    def test_renewed_link_is_rejected(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        _set_renewed_link(server)
        server.replies = [Reply(status=403) for _ in range(10)]

        with pytest.raises(UnauthorizedError):
            _ = read_file(info, 0)

        assert server.file_paths == ['/file', '/file-mirror', '/renewed']
        assert len(server.file_info_paths) == 1

    def test_renewed_link_to_other_file(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        _set_renewed_link(server, bitrate=64)
        server.replies = [Reply(status=403), Reply(status=404)]

        with pytest.raises(NotFoundError) as error:
            _ = read_file(info, 0)

        assert 'same file' in str(error.value.__cause__)
        assert len(server.file_info_paths) == 1

    def test_changed_size_is_rejected(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        server.replies = [Reply(cut_after=0), Reply(content_range='bytes 0-99/100')]

        with pytest.raises(YandexMusicError, match='changed during streaming'):
            _ = read_file(info, 0)

    def test_stalled_connection_is_resumed(self, server: FakeFileServer, is_async: bool, read_file: ReadFile) -> None:
        info = _make_info(server, is_async, timeout=0.3)
        server.replies = [Reply(stall_after=BLOCK_SIZE)]

        assert read_file(info, 0) == CONTENT
        assert len(server.ranges) == 2

    def test_timeout(self, server: FakeFileServer, is_async: bool, read_file: ReadFile) -> None:
        info = _make_info(server, is_async, timeout=0.1)
        server.replies = [Reply(stall_after=0) for _ in range(4)]

        with pytest.raises(TimedOutError):
            _ = read_file(info, 0)

    def test_uses_proxy(self, server: FakeFileServer, is_async: bool, read_file: ReadFile) -> None:
        client = (
            ClientAsync(request=RequestAsync(proxy_url=server.base_url))
            if is_async
            else Client(request=Request(proxy_url=server.base_url))
        )
        url = 'http://cdn.example.com/file'
        info = FileDownloadInfo('12345', 'nq', 'aac-mp4', 192, 'raw', url, [url], client=client)

        assert read_file(info, 0) == CONTENT
        assert server.file_paths == [url]


class TestFileStreamPartialBlock:
    @pytest.mark.parametrize('cut_after', [1, 50_000, BLOCK_SIZE - 1])
    def test_received_bytes_are_kept(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile, cut_after: int
    ) -> None:
        server.replies = [Reply(cut_after=cut_after) for _ in range(5)]

        assert read_file(info, 0) == CONTENT
        assert server.ranges[:5] == [f'bytes={cut_after * number}-' for number in range(5)]

    def test_received_bytes_are_kept_after_stall(
        self, server: FakeFileServer, is_async: bool, read_file: ReadFile
    ) -> None:
        info = _make_info(server, is_async, timeout=0.3)
        server.replies = [Reply(stall_after=50_000) for _ in range(5)]

        assert read_file(info, 0) == CONTENT
        assert server.ranges == [f'bytes={50_000 * number}-' for number in range(6)]

    def test_received_bytes_are_kept_with_encryption(
        self, server: FakeFileServer, is_async: bool, read_file: ReadFile
    ) -> None:
        _ = pytest.importorskip('cryptography.hazmat.primitives.ciphers')
        server.content = decrypt_track(CONTENT, KEY)
        server.replies = [Reply(cut_after=1_003) for _ in range(5)]

        assert read_file(_make_info(server, is_async, transport='encraw'), 7) == CONTENT[7:]
        assert server.ranges[1] == 'bytes=1010-'

    def test_total_failures_are_limited(
        self,
        server: FakeFileServer,
        info: FileDownloadInfo,
        read_file: ReadFile,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr('yandex_music.utils.file_stream.MAX_FAILURES', 20)
        server.replies = [Reply(cut_after=1) for _ in range(100)]

        with pytest.raises(NetworkError):
            _ = read_file(info, 0)

        assert len(server.ranges) == 21

    @pytest.mark.parametrize('reply', [Reply(cut_after=50_000), Reply(stall_after=50_000)])
    def test_old_urllib3(self, server: FakeFileServer, monkeypatch: pytest.MonkeyPatch, reply: Reply) -> None:
        for response_class in HTTPResponse.__mro__:
            if 'read1' in vars(response_class):
                monkeypatch.delattr(response_class, 'read1')

        info = _make_info(server, is_async=False, timeout=0.3)
        server.replies = [reply for _ in range(5)]

        assert _collect_sync(info, 0) == CONTENT
        assert server.ranges == [f'bytes={50_000 * number}-' for number in range(6)]


class TestFileStreamFullResponse:
    @pytest.mark.parametrize('without_content_length', [False, True])
    def test_is_accepted_from_start(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile, without_content_length: bool
    ) -> None:
        server.replies = [Reply(status=200, without_content_length=without_content_length)]

        assert read_file(info, 0) == CONTENT
        assert len(server.ranges) == 1

    def test_is_resumed_by_range(self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile) -> None:
        server.replies = [Reply(status=200, cut_after=50_000)]

        assert read_file(info, 0) == CONTENT
        assert server.ranges == ['bytes=0-', 'bytes=50000-']

    def test_is_rejected_after_disconnect(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        server.replies = [Reply(cut_after=50_000), Reply(status=200)]

        with pytest.raises(YandexMusicError, match='expected status 206, got 200'):
            _ = read_file(info, 0)

    def test_empty_file(self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile) -> None:
        server.content = b''
        server.replies = [Reply(status=200)]

        assert read_file(info, 0) == b''


class TestFileStreamMirrors:
    @pytest.mark.parametrize('status', [400, 401, 403, 404])
    def test_next_mirror_after_rejection(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile, status: int
    ) -> None:
        server.replies = _rejections(status)

        assert read_file(info, 0) == CONTENT
        assert server.file_paths == ['/file', '/file-mirror']
        assert server.file_info_paths == []

    def test_returns_to_first_mirror(self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile) -> None:
        server.replies = _rejections(503, 404)

        assert read_file(info, 0) == CONTENT
        assert server.file_paths == ['/file', '/file-mirror', '/file']

    def test_rejected_mirror_is_not_used_again(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        server.replies = [*_rejections(404), Reply(cut_after=50_000), Reply(cut_after=50_000)]

        assert read_file(info, 0) == CONTENT
        assert server.file_paths == ['/file', '/file-mirror', '/file-mirror', '/file-mirror']

    def test_link_is_renewed_after_all_mirrors(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile
    ) -> None:
        _set_renewed_link(server)
        server.replies = _rejections(404, 404)

        assert read_file(info, 0) == CONTENT
        assert server.file_paths == ['/file', '/file-mirror', '/renewed']

    @pytest.mark.parametrize(
        ('statuses', 'error'),
        [((403, 404, 400), BadRequestError), ((404, 400, 403), UnauthorizedError), ((400, 403, 404), NotFoundError)],
    )
    def test_last_rejection_is_raised(
        self,
        server: FakeFileServer,
        info: FileDownloadInfo,
        read_file: ReadFile,
        statuses: Tuple[int, ...],
        error: Type[YandexMusicError],
    ) -> None:
        _set_renewed_link(server)
        server.replies = _rejections(*statuses)

        with pytest.raises(error):
            _ = read_file(info, 0)

        assert server.file_paths == ['/file', '/file-mirror', '/renewed']
        assert len(server.file_info_paths) == 1

    @pytest.mark.parametrize('file_info_status', [400, 401, 404])
    def test_rejection_is_raised_when_link_cannot_be_renewed(
        self, server: FakeFileServer, info: FileDownloadInfo, read_file: ReadFile, file_info_status: int
    ) -> None:
        server.file_info_status = file_info_status
        server.replies = _rejections(403, 404)

        with pytest.raises(NotFoundError) as error:
            _ = read_file(info, 0)

        assert error.value.__cause__ is not None
        assert error.value.__cause__ is not error.value
        assert len(server.file_info_paths) == 1


class TestFileStreamConnect:
    @staticmethod
    async def _collect_with_limit(info: FileDownloadInfo) -> bytes:
        async def collect() -> bytes:
            return b''.join([block async for block in info.stream_async()])

        return await asyncio.wait_for(collect(), 10)

    @pytest.mark.parametrize('scheme', ['http', 'https'])
    def test_silent_proxy(self, is_async: bool, scheme: str) -> None:
        url = f'{scheme}://cdn.example.com/file'

        with socket.socket() as proxy:
            proxy.bind(('127.0.0.1', 0))
            proxy.listen(16)
            address: Tuple[str, int] = proxy.getsockname()
            proxy_url = f'http://127.0.0.1:{address[1]}'
            client = (
                ClientAsync(request=RequestAsync(proxy_url=proxy_url))
                if is_async
                else Client(request=Request(proxy_url=proxy_url))
            )
            client.request.set_timeout(0.2)
            info = FileDownloadInfo('12345', 'nq', 'aac-mp4', 192, 'raw', url, [url], client=client)

            with pytest.raises(TimedOutError):
                _ = asyncio.run(self._collect_with_limit(info)) if is_async else _collect_sync(info, 0)

    def test_silent_dns(self, server: FakeFileServer, monkeypatch: pytest.MonkeyPatch) -> None:
        _ = pytest.importorskip('aiohttp')

        async def resolve_forever(*_args: object, **_kwargs: object) -> None:
            await asyncio.sleep(60)

        monkeypatch.setattr('aiohttp.connector.TCPConnector._resolve_host', resolve_forever)

        with pytest.raises(TimedOutError):
            _ = asyncio.run(self._collect_with_limit(_make_info(server, is_async=True, timeout=0.2)))

    def test_parallel_downloads_do_not_wait_for_each_other(self) -> None:
        _ = pytest.importorskip('aiohttp')
        server = FakeFileServer(bytes(5_000_000))
        info = _make_info(server, is_async=True, timeout=5)

        async def open_streams() -> None:
            streams = [info.stream_async() for _ in range(101)]
            for stream in streams:
                assert len(await stream.__anext__()) > 0

            for stream in streams:
                await stream.aclose()

        asyncio.run(open_streams())
        assert len(server.ranges) == 101
        server.stop()


class TestFileSize:
    @staticmethod
    def _get_size(info: FileDownloadInfo, is_async: bool) -> int:
        return asyncio.run(info.get_size_async()) if is_async else info.get_size()

    def test_size(self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool) -> None:
        assert self._get_size(info, is_async) == len(CONTENT)
        assert len(server.ranges) == 1

    def test_size_of_encrypted_file(self, server: FakeFileServer, is_async: bool) -> None:
        _ = pytest.importorskip('cryptography')

        assert self._get_size(_make_info(server, is_async, 'encraw'), is_async) == len(CONTENT)

    def test_reads_tail(
        self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool, read_file: ReadFile
    ) -> None:
        size = self._get_size(info, is_async)

        assert read_file(info, size - 100) == CONTENT[-100:]
        assert server.ranges[-1] == f'bytes={size - 100}-'

    def test_size_from_full_response(self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool) -> None:
        server.replies = [Reply(status=200)]

        assert self._get_size(info, is_async) == len(CONTENT)
        assert len(server.ranges) == 1

    def test_unknown_size(self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool) -> None:
        server.replies = [Reply(status=200, without_content_length=True)]

        with pytest.raises(YandexMusicError, match='did not report file size'):
            _ = self._get_size(info, is_async)

        assert len(server.ranges) == 1

    def test_retries_after_error(self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool) -> None:
        server.replies = [Reply(status=503)]

        assert self._get_size(info, is_async) == len(CONTENT)
        assert len(server.ranges) == 2

    def test_attempts_are_limited(self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool) -> None:
        server.replies = [Reply(status=503)] * 10

        with pytest.raises(NetworkError):
            _ = self._get_size(info, is_async)

        assert len(server.ranges) == 4

    def test_expired_link_is_renewed(self, server: FakeFileServer, info: FileDownloadInfo, is_async: bool) -> None:
        _set_renewed_link(server)
        server.replies = _rejections(401, 401)

        assert self._get_size(info, is_async) == len(CONTENT)
        assert server.file_paths[-1] == '/renewed'


class TestFileStreamStop:
    def test_break_closes_connection(self) -> None:
        server = FakeFileServer(bytes(50_000_000))
        info = _make_info(server, is_async=False)

        for block in info.stream():
            assert len(block) > 0
            break

        assert server.client_disconnected.wait(5)
        assert len(server.ranges) == 1
        server.stop()

    def test_aclose_closes_connection(self) -> None:
        _ = pytest.importorskip('aiohttp')
        server = FakeFileServer(bytes(50_000_000))
        info = _make_info(server, is_async=True)

        async def read_one_block() -> bool:
            stream = info.stream_async()
            assert len(await stream.__anext__()) > 0
            await stream.aclose()

            return await asyncio.get_running_loop().run_in_executor(None, server.client_disconnected.wait, 5)

        assert asyncio.run(read_one_block())
        assert len(server.ranges) == 1
        server.stop()


class TestFileStreamDecryption:
    @pytest.fixture(autouse=True)
    def _encrypted_server(self, server: FakeFileServer) -> None:
        _ = pytest.importorskip('cryptography.hazmat.primitives.ciphers')
        server.content = decrypt_track(CONTENT, KEY)

    @pytest.mark.parametrize('start', [0, 5, 16, 65_537, len(CONTENT) - 3, len(CONTENT)])
    def test_decrypts_from_any_byte(
        self, server: FakeFileServer, is_async: bool, read_file: ReadFile, start: int
    ) -> None:
        info = _make_info(server, is_async, transport='encraw')

        assert read_file(info, start) == CONTENT[start:]

    def test_decrypts_after_disconnect_and_key_change(
        self, server: FakeFileServer, is_async: bool, read_file: ReadFile
    ) -> None:
        _set_renewed_link(server, transport='encraw')
        server.path_contents['/renewed'] = decrypt_track(CONTENT, RENEWED_KEY)
        server.replies = [Reply(cut_after=BLOCK_SIZE + 7), Reply(cut_after=BLOCK_SIZE + 9), *_rejections(403, 403)]
        info = _make_info(server, is_async, transport='encraw')

        assert read_file(info, 21) == CONTENT[21:]
        assert server.file_paths[-1] == '/renewed'

    def test_without_cryptography(
        self, server: FakeFileServer, is_async: bool, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setitem(sys.modules, 'cryptography.hazmat.primitives.ciphers', None)
        info = _make_info(server, is_async, transport='encraw')

        with pytest.raises(YandexMusicError, match=r'yandex-music\[crypto\]'):
            _ = info.stream_async() if is_async else info.stream()

        assert server.ranges == []


class TestTrackDecryptor:
    @pytest.mark.parametrize('start', [0, 1, 16, 31, 4096])
    def test_matches_whole_file_decryption(self, start: int) -> None:
        _ = pytest.importorskip('cryptography.hazmat.primitives.ciphers')
        encrypted = CONTENT[:10_000]
        decryptor = TrackDecryptor(KEY, start)

        parts: List[bytes] = [decryptor.decrypt(encrypted[i : i + 77]) for i in range(start, len(encrypted), 77)]

        assert b''.join(parts) == decrypt_track(encrypted, KEY)[start:]
