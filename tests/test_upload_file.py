import asyncio
import io
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

import pytest

from yandex_music import Client, ClientAsync, JSONType
from yandex_music.exceptions import BadRequestError
from yandex_music.utils.upload_file import UploadFile, UploadFileType, get_upload_filename, read_upload_file

CONTENT = b'\x00fake file content\r\n\xff'
FILENAME = 'обложка 1.png'


class UploadHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        assert isinstance(self.server, UploadServer)
        body = self.rfile.read(int(self.headers['Content-Length']))
        self.server.received.append((dict(self.headers.items()), body))

        response = b'{"result": "CREATED"}'
        self.send_response(self.server.status)
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        _ = self.wfile.write(response)


class UploadServer(ThreadingHTTPServer):
    def __init__(self) -> None:
        super().__init__(('127.0.0.1', 0), UploadHandler)
        self.status = 200
        self.received: List[Tuple[Dict[str, str], bytes]] = []

    @property
    def url(self) -> str:
        return f'http://127.0.0.1:{self.server_address[1]}/upload'


@pytest.fixture
def upload_server() -> Iterator[UploadServer]:
    server = UploadServer()
    thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True)
    thread.start()
    yield server
    server.shutdown()
    server.server_close()
    thread.join()


def _upload(
    url: str,
    is_async: bool,
    file: UploadFileType,
    with_authorization: bool = True,
    filename: str = FILENAME,
    headers: Optional[Dict[str, str]] = None,
) -> JSONType:
    extra: Dict[str, Dict[str, str]] = {'headers': headers} if headers is not None else {}
    if is_async:
        _ = pytest.importorskip('aiohttp')
        request_async = ClientAsync('fake-token').request
        return asyncio.run(
            request_async.upload(url, 'image', file, filename, 5, with_authorization=with_authorization, **extra)
        )

    request = Client('fake-token').request
    return request.upload(url, 'image', file, filename, 5, with_authorization=with_authorization, **extra)


def _part_headers(received: Tuple[Dict[str, str], bytes]) -> List[str]:
    headers, body = received
    boundary = headers['Content-Type'].split('boundary=')[1]
    assert body.startswith(f'--{boundary}\r\n'.encode())
    assert body.endswith(f'\r\n--{boundary}--\r\n'.encode())
    return body.split(b'\r\n\r\n')[0].decode('UTF-8').split('\r\n')[1:]


class TestReadUploadFile:
    def test_path(self, tmp_path: Path) -> None:
        path = tmp_path / 'cover.png'
        _ = path.write_bytes(CONTENT)

        assert read_upload_file(path) == UploadFile('cover.png', CONTENT)
        assert read_upload_file(str(path)) == UploadFile('cover.png', CONTENT)
        assert read_upload_file(path, 'other.png') == UploadFile('other.png', CONTENT)

    def test_file_object(self, tmp_path: Path) -> None:
        path = tmp_path / 'cover.png'
        _ = path.write_bytes(CONTENT)

        with path.open('rb') as file:
            assert read_upload_file(file) == UploadFile('cover.png', CONTENT)

    def test_bytes(self) -> None:
        assert read_upload_file(CONTENT, 'cover.png') == UploadFile('cover.png', CONTENT)

    @pytest.mark.parametrize('file', [bytearray(CONTENT), memoryview(CONTENT)], ids=['bytearray', 'memoryview'])
    def test_bytes_like(self, file: UploadFileType) -> None:
        assert read_upload_file(file, 'cover.png') == UploadFile('cover.png', CONTENT)

    @pytest.mark.parametrize('file', [123, io.StringIO('text')], ids=['int', 'text'])
    def test_unsupported_file(self, file: UploadFileType) -> None:
        with pytest.raises(TypeError, match='file must be'):
            _ = read_upload_file(file, 'cover.png')

    @pytest.mark.parametrize('file', [CONTENT, io.BytesIO(CONTENT)], ids=['bytes', 'file'])
    def test_filename_required(self, file: UploadFileType) -> None:
        with pytest.raises(ValueError, match='filename is required'):
            _ = get_upload_filename(file)


@pytest.mark.parametrize('is_async', [False, True], ids=['sync', 'async'])
class TestRequestUpload:
    def test_multipart_body(self, upload_server: UploadServer, is_async: bool) -> None:
        assert _upload(upload_server.url, is_async, CONTENT) == 'CREATED'

        headers, body = upload_server.received[0]
        assert headers['Content-Type'].startswith('multipart/form-data; boundary=')
        assert headers['Authorization'] == 'OAuth fake-token'
        assert b'name="image"' in body
        assert b'\r\n\r\n' + CONTENT + b'\r\n--' in body

    def test_without_authorization(self, upload_server: UploadServer, is_async: bool) -> None:
        assert _upload(upload_server.url, is_async, io.BytesIO(CONTENT), with_authorization=False) == 'CREATED'

        headers, body = upload_server.received[0]
        assert 'Authorization' not in headers
        assert 'X-Yandex-Music-Client' not in headers
        assert 'fake-token' not in str(headers)
        assert CONTENT in body

    def test_error(self, upload_server: UploadServer, is_async: bool) -> None:
        upload_server.status = 400

        with pytest.raises(BadRequestError):
            _ = _upload(upload_server.url, is_async, CONTENT)

    @pytest.mark.parametrize(
        ('filename', 'expected', 'content_type'),
        [
            ('cover.png', 'cover.png', 'image/png'),
            ('песня 1.mp3', 'песня 1.mp3', 'audio/mpeg'),
            ('a"b\\c.png', 'a%22b\\c.png', 'image/png'),
            ('a\r\nX-Fake: 1.png', 'a%0D%0AX-Fake: 1.png', 'image/png'),
            ('noextension', 'noextension', 'application/octet-stream'),
        ],
        ids=['plain', 'cyrillic', 'quote', 'crlf', 'unknown-type'],
    )
    def test_part_headers(
        self, upload_server: UploadServer, is_async: bool, filename: str, expected: str, content_type: str
    ) -> None:
        assert _upload(upload_server.url, is_async, CONTENT, filename=filename) == 'CREATED'

        assert _part_headers(upload_server.received[0]) == [
            f'Content-Disposition: form-data; name="image"; filename="{expected}"',
            f'Content-Type: {content_type}',
        ]

    @pytest.mark.parametrize('with_authorization', [True, False])
    def test_extra_headers(self, upload_server: UploadServer, is_async: bool, with_authorization: bool) -> None:
        extra = {'X-Fake': 'value', 'content-type': 'text/plain'}

        assert _upload(upload_server.url, is_async, CONTENT, with_authorization, headers=extra) == 'CREATED'

        headers, _ = upload_server.received[0]
        assert headers['X-Fake'] == 'value'
        assert [value.split(';')[0] for key, value in headers.items() if key.lower() == 'content-type'] == [
            'multipart/form-data'
        ]
        assert ('Authorization' in headers) is with_authorization

    def test_post_bytes_with_headers(self, upload_server: UploadServer, is_async: bool) -> None:
        body = 'Артист - Трек'.encode()
        content_type = {'Content-Type': 'text/plain; charset=utf-8'}

        if is_async:
            _ = pytest.importorskip('aiohttp')
            _ = asyncio.run(ClientAsync('fake-token').request.post(upload_server.url, body, headers=content_type))
        else:
            _ = Client('fake-token').request.post(upload_server.url, body, headers=content_type)

        headers, received = upload_server.received[0]
        assert received == body
        assert headers['Content-Type'] == 'text/plain; charset=utf-8'
        assert headers['Authorization'] == 'OAuth fake-token'
