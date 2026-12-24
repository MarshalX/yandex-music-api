from pathlib import Path
from typing import TYPE_CHECKING, AsyncGenerator, Generator, List, Optional

from typing_extensions import Self, override

from yandex_music import YandexMusicModel
from yandex_music.utils import model
from yandex_music.utils.decrypt import decrypt_track
from yandex_music.utils.file_stream import (
    FileStreamState,
    get_file_size,
    get_file_size_async,
    get_file_urls,
    stream_file,
    stream_file_async,
)
from yandex_music.utils.request_base import default_timeout

if TYPE_CHECKING:
    from yandex_music import R128, ClientType, JSONType
    from yandex_music.utils.request_base import TimeoutType


@model
class FileDownloadInfo(YandexMusicModel):
    """Класс, представляющий информацию о файле трека для загрузки.

    Note:
        Известные значения поля `quality`: `lossless`, `hq`, `nq`.

        Известные значения поля `codec`: `flac`, `flac-mp4`, `aac-mp4`, `he-aac-mp4`, `aac`, `he-aac`, `mp3`.
        Кодеки с суффиксом `-mp4` поставляются в контейнере MP4.

        Известные значения поля `transport`: `raw`, `encraw`. При `encraw` файл зашифрован ключом из поля `key`,
        методы загрузки расшифровывают его автоматически.

        Для `flac-mp4` поле `bitrate` равно `0`.

    Attributes:
        track_id (:obj:`str`): Уникальный идентификатор трека из запроса.
        quality (:obj:`str`): Качество.
        codec (:obj:`str`): Кодек.
        bitrate (:obj:`int`): Битрейт в кбит/с.
        transport (:obj:`str`): Способ доставки файла.
        url (:obj:`str`): Ссылка на файл. Если сервер прислал только `urls`, первая из них.
        urls (:obj:`list` из :obj:`str`): Ссылки на файл на разных серверах.
        real_id (:obj:`str`, optional): Уникальный идентификатор трека.
        gain (:obj:`bool`, optional): Усиление.
        key (:obj:`str`, optional): Ключ расшифровки в шестнадцатеричном виде для `encraw`.
        r128 (:obj:`yandex_music.R128`, optional): Параметры нормализации громкости.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_id: str
    quality: str
    codec: str
    bitrate: int
    transport: str
    url: str
    urls: List[str]
    real_id: Optional[str] = None
    gain: Optional[bool] = None
    key: Optional[str] = None
    r128: Optional['R128'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_id, self.quality, self.codec, self.transport, self.url)

    @classmethod
    @override
    def de_json(cls, data: 'JSONType', client: 'ClientType') -> Optional[Self]:
        """Десериализация объекта.

        Args:
            data (:obj:`JSONType`): Поля и значения десериализуемого объекта.
            client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.FileDownloadInfo`: Информация о файле трека для загрузки.
        """
        if not cls.is_dict_model_data(data):
            return None

        cls_data = cls.de_nested(cls.cleanup_data(data, client), client)

        urls: Optional[List[str]] = cls_data.get('urls')
        if cls_data.get('url') is None and urls is not None and len(urls) > 0:
            cls_data['url'] = urls[0]

        return cls.construct(cls_data, client)

    def _decrypt(self, data: bytes) -> bytes:
        if self.transport == 'encraw' and self.key is not None and self.key != '':
            return decrypt_track(data, self.key)

        return data

    def download_bytes(self, timeout: 'TimeoutType' = default_timeout) -> bytes:
        """Загрузка трека и возврат в виде байтов.

        Note:
            Файл в `encraw` расшифровывается.

        Args:
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания ответа сервера в секундах. Ограничивает
                ожидание соединения и каждой порции данных, а не всю загрузку. По умолчанию используется значение
                клиента.

        Returns:
            :obj:`bytes`: Трек в виде байтов.
        """
        assert self.valid_client(self.client)
        return self._decrypt(self.client.request.retrieve(get_file_urls(self)[0], timeout=timeout))

    async def download_bytes_async(self, timeout: 'TimeoutType' = default_timeout) -> bytes:
        """Загрузка трека и возврат в виде байтов.

        Note:
            Файл в `encraw` расшифровывается.

        Args:
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания в секундах. Ограничивает всё время запроса
                целиком, включая загрузку файла. По умолчанию используется значение клиента.

        Returns:
            :obj:`bytes`: Трек в виде байтов.
        """
        assert self.valid_async_client(self.client)
        return self._decrypt(await self.client.request.retrieve(get_file_urls(self)[0], timeout=timeout))

    def download(self, filename: str, timeout: 'TimeoutType' = default_timeout) -> None:
        """Загрузка трека.

        Note:
            Файл в `encraw` расшифровывается. Контейнер не меняется: `flac-mp4` и `aac-mp4` сохраняются как MP4.

        Args:
            filename (:obj:`str`): Путь и(или) название файла вместе с расширением.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания ответа сервера в секундах. Ограничивает
                ожидание соединения и каждой порции данных, а не всю загрузку. По умолчанию используется значение
                клиента.
        """
        data = self.download_bytes(timeout)
        _ = Path(filename).write_bytes(data)

    async def download_async(self, filename: str, timeout: 'TimeoutType' = default_timeout) -> None:
        """Загрузка трека.

        Note:
            Файл в `encraw` расшифровывается. Контейнер не меняется: `flac-mp4` и `aac-mp4` сохраняются как MP4.

        Args:
            filename (:obj:`str`): Путь и(или) название файла вместе с расширением.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания в секундах. Ограничивает всё время запроса
                целиком, включая загрузку файла. По умолчанию используется значение клиента.
        """
        import aiofiles

        data = await self.download_bytes_async(timeout)
        async with aiofiles.open(filename, 'wb') as f:
            await f.write(data)

    def stream(self, start: int = 0, timeout: 'TimeoutType' = default_timeout) -> Generator[bytes, None, None]:
        """Потоковая загрузка трека с любого места.

        Note:
            Файл в `encraw` расшифровывается, для этого нужен пакет `cryptography`.

            После обрыва соединения загрузка продолжается с того же байта. Если несколько попыток подряд не дали
            новых данных, вызывается исключение. Если сервер отказал в файле, используется следующий из `urls`. Когда
            отказали все, ссылка обновляется запросом к API, поля объекта при этом не меняются.

            При досрочном выходе из цикла соединение закрывается. Закрыть его явно можно методом ``close()`` генератора.

        Args:
            start (:obj:`int`, optional): Номер байта, с которого начинать. Если он за концом файла, блоков не будет.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания соединения и каждой порции данных в
                секундах, а не всей загрузки. По умолчанию используется значение клиента.

        Returns:
            :obj:`Generator` из :obj:`bytes`: Блоки файла разного размера, не больше 64 КиБ каждый.

        Raises:
            :class:`ValueError`: Если `start` отрицательный.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        assert self.valid_client(self.client)
        return stream_file(self.client, FileStreamState(self, start), timeout)

    def stream_async(self, start: int = 0, timeout: 'TimeoutType' = default_timeout) -> AsyncGenerator[bytes, None]:
        """Потоковая загрузка трека с любого места.

        Note:
            Файл в `encraw` расшифровывается, для этого нужен пакет `cryptography`.

            После обрыва соединения загрузка продолжается с того же байта. Если несколько попыток подряд не дали
            новых данных, вызывается исключение. Если сервер отказал в файле, используется следующий из `urls`. Когда
            отказали все, ссылка обновляется запросом к API, поля объекта при этом не меняются.

            При досрочном выходе из цикла вызовите ``aclose()`` генератора, чтобы сразу закрыть соединение.

        Args:
            start (:obj:`int`, optional): Номер байта, с которого начинать. Если он за концом файла, блоков не будет.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания соединения и каждой порции данных в
                секундах, а не всей загрузки. По умолчанию используется значение клиента.

        Returns:
            :obj:`AsyncGenerator` из :obj:`bytes`: Блоки файла разного размера, не больше 64 КиБ каждый.

        Raises:
            :class:`ValueError`: Если `start` отрицательный.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        assert self.valid_async_client(self.client)
        return stream_file_async(self.client, FileStreamState(self, start), timeout)

    def get_size(self, timeout: 'TimeoutType' = default_timeout) -> int:
        """Размер файла в байтах. Файл при этом не загружается.

        Note:
            Нужен для загрузки с конца: например, чтобы получить последние байты через :meth:`stream`.

            Каждый вызов выполняет запрос. Для `encraw` нужен пакет `cryptography`.

        Args:
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания соединения и ответа в секундах.
                По умолчанию используется значение клиента.

        Returns:
            :obj:`int`: Размер файла в байтах.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        assert self.valid_client(self.client)
        return get_file_size(self.client, FileStreamState(self, 0), timeout)

    async def get_size_async(self, timeout: 'TimeoutType' = default_timeout) -> int:
        """Размер файла в байтах. Файл при этом не загружается.

        Note:
            Нужен для загрузки с конца: например, чтобы получить последние байты через :meth:`stream_async`.

            Каждый вызов выполняет запрос. Для `encraw` нужен пакет `cryptography`.

        Args:
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания соединения и ответа в секундах.
                По умолчанию используется значение клиента.

        Returns:
            :obj:`int`: Размер файла в байтах.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        assert self.valid_async_client(self.client)
        return await get_file_size_async(self.client, FileStreamState(self, 0), timeout)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`download_bytes`
    downloadBytes = download_bytes
    #: Псевдоним для :attr:`download_bytes_async`
    downloadBytesAsync = download_bytes_async
    #: Псевдоним для :attr:`download_async`
    downloadAsync = download_async
    #: Псевдоним для :attr:`stream_async`
    streamAsync = stream_async
    #: Псевдоним для :attr:`get_size`
    getSize = get_size
    #: Псевдоним для :attr:`get_size_async`
    getSizeAsync = get_size_async
