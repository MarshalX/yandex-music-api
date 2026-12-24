from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover


@model
class PlaylistPersonalData(YandexMusicModel):
    """Класс, представляющий персональные данные плейлиста.

    Attributes:
        ever_played (:obj:`bool`, optional): Слушал ли пользователь плейлист.
        cover_without_text (:obj:`yandex_music.Cover`, optional): Обложка без текста.
        url_part (:obj:`str`, optional): Часть ссылки на плейлист.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    ever_played: Optional[bool] = None
    cover_without_text: Optional['Cover'] = None
    url_part: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.ever_played, self.url_part)
