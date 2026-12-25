from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonRelease


@model
class SkeletonArtistRelease(YandexMusicModel):
    """Класс, представляющий блок скелетона с релизом исполнителя.

    Note:
        Поле `presaved` приходит только для будущего релиза.

    Attributes:
        release (:obj:`yandex_music.SkeletonRelease`, optional): Релиз.
        presaved (:obj:`bool`, optional): Сохранён ли будущий релиз.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    release: Optional['SkeletonRelease'] = None
    presaved: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.release, self.presaved)
