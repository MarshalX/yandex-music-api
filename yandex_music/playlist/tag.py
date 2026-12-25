from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class Tag(YandexMusicModel):
    """Класс, представляющий тег (подборку).

    Attributes:
        id (:obj:`str`): Уникальный идентификатор тега.
        value (:obj:`str`): Значение тега (название в lower case).
        name (:obj:`str`): Название тега (отображаемое).
        og_description (:obj:`str`): Описание тега для OpenGraph.
        og_image (:obj:`str`, optional): Ссылка на изображение для OpenGraph.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: str
    value: str
    name: str
    og_description: str
    og_image: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id,)

    def get_og_image_url(self, size: str = '300x300') -> str:
        """Возвращает URL изображения для OpenGraph.

        Note:
            Если API вернул прямую ссылку без места для размера, `size` не используется.

        Args:
            size (:obj:`str`, optional): Размер изображения.

        Returns:
            :obj:`str`: URL изображения.
        """
        assert isinstance(self.og_image, str)
        url = self.og_image.replace('%%', size)

        return url if url.startswith('https://') else f'https://{url}'

    def download_og_image(self, filename: str, size: str = '300x300') -> None:
        """Загрузка изображения для OpenGraph.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер изображения.
        """
        assert self.valid_client(self.client)
        self.client.request.download(self.get_og_image_url(size), filename)

    async def download_og_image_async(self, filename: str, size: str = '300x300') -> None:
        """Загрузка изображения для OpenGraph.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер изображения.
        """
        assert self.valid_async_client(self.client)
        await self.client.request.download(self.get_og_image_url(size), filename)

    def download_og_image_bytes(self, size: str = '300x300') -> bytes:
        """Загрузка изображения для OpenGraph и возврат в виде байтов.

        Args:
            size (:obj:`str`, optional): Размер изображения.

        Returns:
            :obj:`bytes`: Изображение в виде байтов.
        """
        assert self.valid_client(self.client)
        return self.client.request.retrieve(self.get_og_image_url(size))

    async def download_og_image_bytes_async(self, size: str = '300x300') -> bytes:
        """Загрузка изображения для OpenGraph и возврат в виде байтов.

        Args:
            size (:obj:`str`, optional): Размер изображения.

        Returns:
            :obj:`bytes`: Изображение в виде байтов.
        """
        assert self.valid_async_client(self.client)
        return await self.client.request.retrieve(self.get_og_image_url(size))

    # camelCase псевдонимы

    #: Псевдоним для :attr:`get_og_image_url`
    getOgImageUrl = get_og_image_url
    #: Псевдоним для :attr:`download_og_image`
    downloadOgImage = download_og_image
    #: Псевдоним для :attr:`download_og_image_async`
    downloadOgImageAsync = download_og_image_async
    #: Псевдоним для :attr:`download_og_image_bytes`
    downloadOgImageBytes = download_og_image_bytes
    #: Псевдоним для :attr:`download_og_image_bytes_async`
    downloadOgImageBytesAsync = download_og_image_bytes_async
