from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover


@model
class WaveRoomMember(YandexMusicModel):
    """Класс, представляющий участника комнаты.

    Note:
        Известные значения поля `status`: `ACTIVE`, `INACTIVE_EXIT`, `INACTIVE_SUBSCRIPTION`.

    Attributes:
        uid (:obj:`int`, optional): Уникальный идентификатор пользователя.
        name (:obj:`str`, optional): Имя.
        cover (:obj:`yandex_music.Cover`, optional): Аватар.
        status (:obj:`str`, optional): Статус.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    uid: Optional[int] = None
    name: Optional[str] = None
    cover: Optional['Cover'] = None
    status: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.uid,)
