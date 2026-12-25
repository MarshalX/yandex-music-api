from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonBlockContent


@model
class SkeletonSource(YandexMusicModel):
    """Класс, представляющий источник данных блока скелетона.

    Attributes:
        uri (:obj:`str`, optional): URI для загрузки данных блока.
        count_web (:obj:`int`, optional): Количество элементов для веб-версии.
        count (:obj:`int`, optional): Количество элементов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    uri: Optional[str] = None
    count_web: Optional[int] = None
    count: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.uri,)

    def fetch_block(self, count: Optional[int] = None) -> Optional['SkeletonBlockContent']:
        """Сокращение для::

            client.skeleton_block(source, count)

        Note:
            Если в ответе есть только пустой список `items`, всегда возвращается :obj:`yandex_music.LandingItems`.

        Returns:
            :obj:`yandex_music.SkeletonBlockContent` | :obj:`None`: Содержимое блока или :obj:`None`.
        """
        assert self.valid_client(self.client)
        return self.client.skeleton_block(self, count)

    async def fetch_block_async(self, count: Optional[int] = None) -> Optional['SkeletonBlockContent']:
        """Сокращение для::

            await client.skeleton_block(source, count)

        Note:
            Если в ответе есть только пустой список `items`, всегда возвращается :obj:`yandex_music.LandingItems`.

        Returns:
            :obj:`yandex_music.SkeletonBlockContent` | :obj:`None`: Содержимое блока или :obj:`None`.
        """
        assert self.valid_async_client(self.client)
        return await self.client.skeleton_block(self, count)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`fetch_block`
    fetchBlock = fetch_block
    #: Псевдоним для :attr:`fetch_block_async`
    fetchBlockAsync = fetch_block_async
