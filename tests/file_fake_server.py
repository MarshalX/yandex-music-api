"""Локальный фейковый сервер аудиофайлов для тестов потоковой загрузки.

Отдаёт один файл по `Range`, отвечает на `/get-file-info` новой ссылкой и работает как HTTP-прокси.
Поведение каждого запроса файла задаётся очередью `replies`, после неё сервер отвечает правильно.
"""

import json
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import TYPE_CHECKING, Dict, List, Optional

from typing_extensions import override

if TYPE_CHECKING:
    from yandex_music import JSONType


WRITE_SIZE = 65_536


@dataclass
class Reply:
    """Отклонение от правильного ответа на один запрос файла."""

    status: int = 206
    content_range: Optional[str] = None
    without_content_range: bool = False
    without_content_length: bool = False
    cut_after: Optional[int] = None
    stall_after: Optional[int] = None


class FakeFileHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        fake = self._fake

        if '/get-file-info' in self.path:
            fake.file_info_paths.append(self.path)
            self._send(fake.file_info_status, json.dumps({'result': {'downloadInfo': fake.file_info}}).encode('UTF-8'))
            return

        fake.file_paths.append(self.path)
        fake.ranges.append(self.headers.get('Range', ''))
        fake.file_headers.append(dict(self.headers.items()))
        self._send_file(fake.replies.pop(0) if len(fake.replies) > 0 else Reply())

    @property
    def _fake(self) -> 'FakeFileServer':
        assert isinstance(self.server, FakeFileServer)
        return self.server

    def _send_file(self, reply: Reply) -> None:
        content = self._fake.path_contents.get(self.path, self._fake.content)
        range_header = self.headers.get('Range')
        start = int(range_header.split('=')[1].rstrip('-')) if range_header is not None else 0

        if reply.status == 200 or (reply.status == 206 and range_header is None):
            self._send(200, content, reply=reply)
        elif reply.status != 206:
            self._send(reply.status, b'<html>error</html>')
        elif start >= len(content):
            self._send(416, b'')
        else:
            self._send_range(content, start, reply)

    def _send_range(self, content: bytes, start: int, reply: Reply) -> None:
        content_range = reply.content_range
        if content_range is None and not reply.without_content_range:
            content_range = f'bytes {start}-{len(content) - 1}/{len(content)}'

        self._send(206, content[start:], content_range, reply)

    def _send(
        self, status: int, body: bytes, content_range: Optional[str] = None, reply: Optional[Reply] = None
    ) -> None:
        self.send_response(status)
        if reply is None or not reply.without_content_length:
            self.send_header('Content-Length', str(len(body)))
        if content_range is not None:
            self.send_header('Content-Range', content_range)
        self.end_headers()

        try:
            self._send_body(body, reply if reply is not None else Reply())
        except OSError:
            self._fake.client_disconnected.set()

    def _send_body(self, body: bytes, reply: Reply) -> None:
        if reply.stall_after is not None:
            _ = self.wfile.write(body[: reply.stall_after])
            _ = self._fake.stopped.wait(10)
            return

        sent = memoryview(body)[: reply.cut_after]
        for start in range(0, len(sent), WRITE_SIZE):
            _ = self.wfile.write(sent[start : start + WRITE_SIZE])

    @override
    def log_message(self, format: str, *args: object) -> None:
        """Не выводит журнал запросов."""


class FakeFileServer(ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False
    request_queue_size = 128

    def __init__(self, content: bytes) -> None:
        super().__init__(('127.0.0.1', 0), FakeFileHandler)

        self.content = content
        self.path_contents: Dict[str, bytes] = {}
        self.replies: List[Reply] = []
        self.file_info: Dict[str, JSONType] = {}
        self.file_info_status = 200

        self.file_paths: List[str] = []
        self.ranges: List[str] = []
        self.file_headers: List[Dict[str, str]] = []
        self.file_info_paths: List[str] = []

        self.client_disconnected = threading.Event()
        self.stopped = threading.Event()

        threading.Thread(target=self.serve_forever, args=(0.01,), daemon=True).start()

    @property
    def base_url(self) -> str:
        return f'http://127.0.0.1:{self.server_port}'

    def stop(self) -> None:
        self.stopped.set()
        self.shutdown()
        self.server_close()
