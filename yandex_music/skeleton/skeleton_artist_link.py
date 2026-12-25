from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ArtistLink, ClientType


@model
class SkeletonArtistLink(YandexMusicModel):
    """Класс, представляющий блок скелетона со ссылкой на страницу исполнителя.

    Attributes:
        link (:obj:`yandex_music.ArtistLink`, optional): Ссылка.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    link: Optional['ArtistLink'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.link,)
