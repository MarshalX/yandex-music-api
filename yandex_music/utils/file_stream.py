"""Потоковая загрузка аудиофайлов."""

import asyncio
import time
from contextlib import contextmanager
from typing import TYPE_CHECKING, AsyncGenerator, Generator, List, Optional

from yandex_music.exceptions import BadRequestError, NetworkError, NotFoundError, UnauthorizedError, YandexMusicError
from yandex_music.utils.decrypt import TrackDecryptor

if TYPE_CHECKING:
    from yandex_music import Client, ClientAsync, FileDownloadInfo, FileInfo
    from yandex_music.utils.request_base import TimeoutType

RETRY_DELAYS = (0.0, 1.0, 3.0)
"""Задержки в секундах перед повторными запросами, если после обрыва не получено ни одного блока."""

MAX_FAILURES = 100
""":obj:`int`: Наибольшее число неудачных запросов за всю загрузку, даже если между ними приходили данные."""

REJECTIONS = (UnauthorizedError, BadRequestError, NotFoundError)
""":obj:`tuple`: Отказы сервера, после которых повторять запрос по той же ссылке нет смысла."""


def get_file_urls(info: 'FileDownloadInfo') -> List[str]:
    """Собирает ссылки на файл в порядке использования.

    Args:
        info (:obj:`yandex_music.FileDownloadInfo`): Информация о файле.

    Returns:
        :obj:`list` из :obj:`str`: Ссылки без повторов, хотя бы одна.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Если сервер не прислал ни одной ссылки.
    """
    url: Optional[str] = info.url
    urls: Optional[List[str]] = info.urls
    candidates = [url, *(urls if urls is not None else [])]
    found = [candidate for candidate in dict.fromkeys(candidates) if candidate is not None and candidate != '']
    if len(found) == 0:
        raise YandexMusicError(f'Server did not return links to the file of track {info.track_id}')

    return found


class FileStreamState:
    """Состояние потоковой загрузки файла: позиция, расшифровка, повторы и обновление ссылки.

    Args:
        info (:obj:`yandex_music.FileDownloadInfo`): Информация о файле.
        start (:obj:`int`): Номер байта, с которого начинается загрузка.

    Attributes:
        info (:obj:`yandex_music.FileDownloadInfo`): Информация о файле с действующей ссылкой.
        position (:obj:`int`): Номер следующего байта.
        link_expired (:obj:`bool`): Нужно ли обновить ссылку перед следующим запросом.
        retry_delay (:obj:`float`): Задержка перед следующим запросом в секундах.

    Raises:
        :class:`ValueError`: Если `start` отрицательный.
        :class:`yandex_music.exceptions.YandexMusicError`: Если нет ссылок на файл или файл зашифрован и не установлен
            пакет `cryptography`.
    """

    def __init__(self, info: 'FileDownloadInfo', start: int) -> None:
        if start < 0:
            raise ValueError('start must not be negative')

        self.info = info
        self.position = start
        self.link_expired = False
        self.retry_delay = 0.0

        self._size: Optional[int] = None
        self._failures = 0
        self._total_failures = 0
        self._link_renewed = False
        self._rejection: Optional[YandexMusicError] = None
        self._urls = get_file_urls(self.info)
        self._decryptor = self._create_decryptor()

    @property
    def url(self) -> str:
        """:obj:`str`: Ссылка для следующего запроса. После каждой неудачи берётся другой сервер."""
        return self._urls[self._failures % len(self._urls)]

    @property
    def size(self) -> Optional[int]:
        """:obj:`int` | :obj:`None`: Полный размер файла в байтах, если он уже известен."""
        return self._size

    @property
    def is_finished(self) -> bool:
        """:obj:`bool`: Загружен ли файл до конца."""
        return self._size is not None and self.position >= self._size

    def _create_decryptor(self) -> Optional[TrackDecryptor]:
        if self.info.transport == 'encraw' and self.info.key is not None and self.info.key != '':
            return TrackDecryptor(self.info.key, self.position)

        return None

    def set_size(self, size: Optional[int]) -> None:
        """Запоминает размер файла.

        Args:
            size (:obj:`int` | :obj:`None`): Полный размер файла в байтах, если сервер его сообщил.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Если размер изменился во время загрузки.
        """
        if size is None:
            return

        if self._size is not None and self._size != size:
            raise YandexMusicError(f'File has changed during streaming: size was {self._size}, now {size}')

        self._size = size

    def finish_out_of_range(self) -> None:
        """Завершает загрузку, которая началась за концом файла.

        Raises:
            :class:`yandex_music.exceptions.NetworkError`: Если известно, что файл загружен не до конца.
        """
        if self._size is not None:
            raise NetworkError(f'Server rejected range from {self.position} of {self._size} bytes')

        self._size = self.position

    def process_block(self, block: bytes) -> bytes:
        """Сдвигает позицию и расшифровывает блок.

        Args:
            block (:obj:`bytes`): Полученные данные.

        Returns:
            :obj:`bytes`: Данные файла.
        """
        self.position += len(block)
        self.retry_delay = 0.0
        self._failures = 0
        self._link_renewed = False

        if self._decryptor is None:
            return block

        return self._decryptor.decrypt(block)

    def ensure_complete(self) -> None:
        """Проверяет, что ответ сервера не оборвался раньше конца файла.

        Note:
            Если сервер не сообщил размер, концом файла считается конец ответа.

        Raises:
            :class:`yandex_music.exceptions.NetworkError`: Если получены не все данные.
        """
        if self._size is None:
            self._size = self.position

        if not self.is_finished:
            raise NetworkError(f'Connection closed at {self.position} of {self._size} bytes')

    @contextmanager
    def handle_errors(self) -> Generator[None, None, None]:
        """Подавляет ошибки, после которых загрузку можно продолжить, и готовит следующую попытку.

        Note:
            Сервер, который отказал в файле, больше не используется. Когда отказали все, ссылка обновляется один раз.

        Yields:
            :obj:`None`: Управление коду, который выполняет запрос.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Последний отказ, если отказали все серверы и обновление
                ссылки не помогло.
            :class:`yandex_music.exceptions.NetworkError`: Если попытки закончились.
        """
        try:
            yield
        except YandexMusicError as e:
            is_rejection = isinstance(e, REJECTIONS)
            is_temporary = isinstance(e, NetworkError) and not is_rejection

            if self.link_expired and self._rejection is not None and not is_temporary:
                raise self._rejection from e

            if self._total_failures == MAX_FAILURES:
                raise

            self._total_failures += 1
            can_continue = (is_temporary and self._schedule_retry()) or (is_rejection and self._reject_url(e))
            if not can_continue:
                raise

    def _schedule_retry(self) -> bool:
        if self._failures == len(RETRY_DELAYS):
            return False

        self.retry_delay = RETRY_DELAYS[self._failures]
        self._failures += 1

        return True

    def _reject_url(self, error: YandexMusicError) -> bool:
        self._rejection = error
        self.retry_delay = 0.0

        remaining_urls = [url for url in self._urls if url != self.url]
        if len(remaining_urls) > 0:
            self._urls = remaining_urls

            return True

        if self._link_renewed:
            return False

        self.link_expired = True
        self._link_renewed = True

        return True

    def renew_link(self, file_info: Optional['FileInfo']) -> None:
        """Заменяет истёкшую ссылку.

        Args:
            file_info (:obj:`yandex_music.FileInfo` | :obj:`None`): Новая информация о том же файле.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Если сервер не вернул тот же файл.
        """
        info = file_info.download_info if file_info is not None else None
        if info is None or (info.codec, info.bitrate) != (self.info.codec, self.info.bitrate):
            raise YandexMusicError('Server did not return a new link for the same file')

        self.info = info
        self.link_expired = False
        self._urls = get_file_urls(self.info)
        self._decryptor = self._create_decryptor()


def stream_file(client: 'Client', state: FileStreamState, timeout: 'TimeoutType') -> Generator[bytes, None, None]:
    """Загружает файл по частям.

    Args:
        client (:obj:`yandex_music.Client`): Клиент Yandex Music.
        state (:obj:`FileStreamState`): Состояние загрузки.
        timeout (:obj:`int` | :obj:`float`): Время ожидания соединения и каждой порции данных в секундах.

    Yields:
        :obj:`bytes`: Следующий блок файла.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
    """
    while not state.is_finished:
        time.sleep(state.retry_delay)

        with state.handle_errors():
            _renew_expired_link(client, state, timeout)

            with client.request.stream_range(state.url, state.position, timeout) as response:
                if response is None:
                    state.finish_out_of_range()

                    return

                state.set_size(response.size)
                for block in response.blocks:
                    yield state.process_block(block)

            state.ensure_complete()


async def stream_file_async(
    client: 'ClientAsync', state: FileStreamState, timeout: 'TimeoutType'
) -> AsyncGenerator[bytes, None]:
    """Загружает файл по частям.

    Args:
        client (:obj:`yandex_music.ClientAsync`): Клиент Yandex Music.
        state (:obj:`FileStreamState`): Состояние загрузки.
        timeout (:obj:`int` | :obj:`float`): Время ожидания соединения и каждой порции данных в секундах.

    Yields:
        :obj:`bytes`: Следующий блок файла.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
    """
    while not state.is_finished:
        await asyncio.sleep(state.retry_delay)

        with state.handle_errors():
            await _renew_expired_link_async(client, state, timeout)

            async with client.request.stream_range(state.url, state.position, timeout) as response:
                if response is None:
                    state.finish_out_of_range()

                    return

                state.set_size(response.size)
                async for block in response.blocks:
                    yield state.process_block(block)

            state.ensure_complete()


def get_file_size(client: 'Client', state: FileStreamState, timeout: 'TimeoutType') -> int:
    """Узнаёт размер файла, не загружая его.

    Args:
        client (:obj:`yandex_music.Client`): Клиент Yandex Music.
        state (:obj:`FileStreamState`): Состояние загрузки с начала файла.
        timeout (:obj:`int` | :obj:`float`): Время ожидания соединения и ответа в секундах.

    Returns:
        :obj:`int`: Размер в байтах.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
    """
    while state.size is None:
        time.sleep(state.retry_delay)

        with state.handle_errors():
            _renew_expired_link(client, state, timeout)

            with client.request.stream_range(state.url, state.position, timeout) as response:
                if response is None:
                    state.finish_out_of_range()
                elif response.size is None:
                    raise YandexMusicError('Server did not report file size')
                else:
                    state.set_size(response.size)

    return state.size


async def get_file_size_async(client: 'ClientAsync', state: FileStreamState, timeout: 'TimeoutType') -> int:
    """Узнаёт размер файла, не загружая его.

    Args:
        client (:obj:`yandex_music.ClientAsync`): Клиент Yandex Music.
        state (:obj:`FileStreamState`): Состояние загрузки с начала файла.
        timeout (:obj:`int` | :obj:`float`): Время ожидания соединения и ответа в секундах.

    Returns:
        :obj:`int`: Размер в байтах.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
    """
    while state.size is None:
        await asyncio.sleep(state.retry_delay)

        with state.handle_errors():
            await _renew_expired_link_async(client, state, timeout)

            async with client.request.stream_range(state.url, state.position, timeout) as response:
                if response is None:
                    state.finish_out_of_range()
                elif response.size is None:
                    raise YandexMusicError('Server did not report file size')
                else:
                    state.set_size(response.size)

    return state.size


def _renew_expired_link(client: 'Client', state: FileStreamState, timeout: 'TimeoutType') -> None:
    if not state.link_expired:
        return

    info = state.info
    state.renew_link(
        client.tracks_file_info(info.track_id, info.quality, [info.codec], info.transport, timeout=timeout)
    )


async def _renew_expired_link_async(client: 'ClientAsync', state: FileStreamState, timeout: 'TimeoutType') -> None:
    if not state.link_expired:
        return

    info = state.info
    state.renew_link(
        await client.tracks_file_info(info.track_id, info.quality, [info.codec], info.transport, timeout=timeout)
    )
