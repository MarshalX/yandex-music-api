"""Плеер Ynison на mpv.

Компьютер появляется в списке устройств Яндекс Музыки. Выберите его в приложении,
и музыка заиграет здесь, а управлять ей можно с телефона.

Звук играет mpv: пример запускает его и общается с ним через JSON IPC.
Нужен Linux или macOS с установленным mpv.

Запуск: TOKEN=<ваш токен> python ynison_player.py
"""

import json
import logging
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from queue import Empty, Queue
from types import FrameType
from typing import Callable, Dict, Optional

from typing_extensions import override

from yandex_music import Client
from yandex_music.ynison import QueueBuilder, YnisonPlayer
from yandex_music.ynison.playback import DeviceProfile, PlayerHandler, QueueItem

TOKEN = os.environ.get('TOKEN')
TIMEOUT = 20.0
PROGRESS_INTERVAL = 1.0


class Mpv:
    """Процесс mpv и соединение с ним."""

    def __init__(self, executable: str, on_event: Callable[[Dict[str, object]], None]) -> None:
        self._on_event = on_event
        self._replies: Queue[Dict[str, object]] = Queue()
        self._lock = threading.Lock()
        self._request_id = 0

        self._directory = tempfile.TemporaryDirectory(prefix='ynison-mpv-')
        path = str(Path(self._directory.name) / 'socket')
        try:
            self._process = subprocess.Popen(
                [executable, '--idle', '--no-video', '--no-terminal', f'--input-ipc-server={path}']
            )
        except OSError:
            self._directory.cleanup()
            raise
        try:
            self._socket = self._open_socket(path)
        except BaseException:
            self.close()
            raise
        threading.Thread(target=self._read, daemon=True).start()

    def command(self, *args: object) -> None:
        with self._lock:
            self._request_id += 1
            request = {'command': args, 'request_id': self._request_id}
            self._socket.sendall(json.dumps(request).encode() + b'\n')
            reply = self._wait_reply(self._request_id)

        if reply.get('error') != 'success':
            raise RuntimeError(f'mpv отклонил команду {args[0]}: {reply.get("error")}')

    def wait(self) -> int:
        return self._process.wait()

    def close(self) -> None:
        self._process.terminate()
        try:
            _ = self._process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self._process.kill()
            _ = self._process.wait()
        self._directory.cleanup()

    def _wait_reply(self, request_id: int) -> Dict[str, object]:
        deadline = time.monotonic() + TIMEOUT

        while True:
            try:
                reply = self._replies.get(timeout=max(deadline - time.monotonic(), 0))
            except Empty:
                raise TimeoutError('mpv не отвечает') from None
            if reply.get('request_id') == request_id:
                return reply

    def _open_socket(self, path: str) -> socket.socket:
        connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        deadline = time.monotonic() + TIMEOUT

        while connection.connect_ex(path) != 0:
            if self._process.poll() is not None:
                raise RuntimeError(f'mpv завершился при запуске с кодом {self._process.returncode}')
            if time.monotonic() > deadline:
                raise TimeoutError('mpv не запустился')
            time.sleep(0.05)

        return connection

    def _read(self) -> None:
        with self._socket.makefile('rb') as lines:
            for line in lines:
                message = json.loads(line)
                if 'event' in message:
                    self._on_event(message)
                else:
                    self._replies.put(message)


class MpvHandler(PlayerHandler):
    """Выполняет команды Ynison в mpv и сообщает обратно о том, что происходит со звуком."""

    def __init__(self, client: Client, executable: str) -> None:
        self.player: Optional[YnisonPlayer] = None
        self._client = client
        self._loaded: Queue[Optional[str]] = Queue()
        self._item: Optional[QueueItem] = None
        self._duration_ms = 0
        self._reported_at = 0.0

        self.mpv = Mpv(executable, self._handle_event)
        try:
            for index, name in enumerate(('time-pos', 'duration', 'pause', 'volume')):
                self.mpv.command('observe_property', index + 1, name)
        except BaseException:
            self.mpv.close()
            raise

    @override
    def load(self, item: QueueItem, position_ms: int, paused: bool) -> None:
        info = self._client.tracks_file_info(item.id, quality='hq', codecs=['mp3'])
        if info is None or info.download_info is None:
            raise RuntimeError(f'Нет файла для трека: {item.title}')

        self._item = None
        self._duration_ms = 0
        self._loaded = Queue()
        self.mpv.command('set_property', 'pause', paused)
        self.mpv.command('set_property', 'start', str(position_ms / 1000))
        self.mpv.command('loadfile', info.download_info.url)

        try:
            error = self._loaded.get(timeout=TIMEOUT)
        except Empty:
            raise TimeoutError('mpv не загрузил трек') from None
        if error is not None:
            raise RuntimeError(f'mpv не смог открыть трек: {error}')

        self._item = item
        print(f'Играет: {item.title}')

    @override
    def play(self) -> None:
        self.mpv.command('set', 'pause', 'no')

    @override
    def pause(self) -> None:
        self.mpv.command('set', 'pause', 'yes')

    @override
    def seek(self, position_ms: int) -> None:
        self.mpv.command('seek', position_ms / 1000, 'absolute')

    @override
    def stop(self) -> None:
        self._item = None
        self.mpv.command('stop')

    @override
    def set_volume(self, volume: float) -> None:
        self.mpv.command('set_property', 'volume', volume * 100)

    @override
    def set_speed(self, speed: float) -> None:
        self.mpv.command('set_property', 'speed', speed)

    def _handle_event(self, message: Dict[str, object]) -> None:
        event = message['event']

        if event == 'file-loaded':
            self._loaded.put(None)
        elif event == 'end-file':
            self._handle_end(str(message.get('reason')), str(message.get('file_error')))
        elif event == 'property-change' and self.player is not None:
            self._handle_property(self.player, str(message.get('name')), message.get('data'))

    def _handle_end(self, reason: str, error: str) -> None:
        item = self._item

        if reason == 'error' and item is None:
            self._loaded.put(error)
        elif self.player is None or item is None:
            return
        elif reason == 'eof':
            self.player.report_finished(item)
        elif reason == 'error':
            self.player.report_error(item, RuntimeError(error))

    def _handle_property(self, player: YnisonPlayer, name: str, value: object) -> None:
        if isinstance(value, bool):
            if self._item is not None and value:
                player.report_paused()
            elif self._item is not None:
                player.report_playing()
        elif not isinstance(value, (int, float)):
            return
        elif name == 'duration':
            self._duration_ms = int(value * 1000)
        elif name == 'volume':
            player.report_volume(value / 100)
        elif name == 'time-pos' and time.monotonic() - self._reported_at >= PROGRESS_INTERVAL:
            self._reported_at = time.monotonic()
            player.report_progress(int(value * 1000), self._duration_ms)


def exit_on_signal(_signal: int, _frame: Optional[FrameType]) -> None:
    sys.exit(0)


def play(token: str, client: Client, handler: MpvHandler) -> None:
    crashes: Queue[int] = Queue()
    device = DeviceProfile('mpv', app_name='ynison-player-example', app_version='1.0')
    player = YnisonPlayer(token, handler, device, queue_provider=QueueBuilder(client))
    handler.player = player

    def watch() -> None:
        crashes.put(handler.mpv.wait())
        while not player.is_running:
            time.sleep(0.1)
        player.disconnect()

    threading.Thread(target=watch, daemon=True).start()
    print('Выберите устройство «mpv» в приложении Яндекс Музыки. Выход: Ctrl+C')
    player.connect()
    if not crashes.empty():
        sys.exit(f'mpv завершился с кодом {crashes.get()}, пример остановлен.')


def main() -> None:
    if TOKEN is None:
        sys.exit('Укажите токен в переменной окружения TOKEN.')
    mpv_path = shutil.which('mpv')
    if mpv_path is None:
        sys.exit('Установите mpv: https://mpv.io/installation/')

    logging.basicConfig(level=logging.WARNING)
    _ = signal.signal(signal.SIGTERM, exit_on_signal)

    client = Client(TOKEN).init()
    handler = MpvHandler(client, mpv_path)
    try:
        play(TOKEN, client, handler)
    finally:
        handler.mpv.close()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Выход.')
