from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonCollectionCard


@model
class SkeletonLikesAndHistory(YandexMusicModel):
    """Класс, представляющий блок скелетона с любимыми треками и историей прослушивания.

    Attributes:
        favorites (:obj:`yandex_music.SkeletonCollectionCard`, optional): Карточка любимых треков.
        history (:obj:`yandex_music.SkeletonCollectionCard`, optional): Карточка истории прослушивания.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    favorites: Optional['SkeletonCollectionCard'] = None
    history: Optional['SkeletonCollectionCard'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.favorites, self.history)
