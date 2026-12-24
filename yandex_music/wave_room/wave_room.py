from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Wave, WaveRoomMember


@model
class WaveRoom(YandexMusicModel):
    """Класс, представляющий комнату для совместного прослушивания волны.

    Note:
        Известные значения поля `status`: `ENABLED`, `DISABLED`, `DRAFT`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор комнаты.
        name (:obj:`str`, optional): Название.
        owner (:obj:`yandex_music.WaveRoomMember`, optional): Владелец.
        members (:obj:`list` из :obj:`yandex_music.WaveRoomMember`, optional): Участники.
        wave (:obj:`yandex_music.Wave`, optional): Общая волна.
        status (:obj:`str`, optional): Статус.
        timestamp (:obj:`str`, optional): Дата и время.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    name: Optional[str] = None
    owner: Optional['WaveRoomMember'] = None
    members: Optional[List['WaveRoomMember']] = None
    wave: Optional['Wave'] = None
    status: Optional[str] = None
    timestamp: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id,)
