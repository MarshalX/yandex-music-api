from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class LyricView(YandexMusicModel):
    """Класс, представляющий просмотр текста трека.

    Note:
        Объект отправляется в :meth:`yandex_music.Client.lyric_views`. Незаполненные поля в запрос не попадают.

        Известные значения поля `lyric_format`: `TEXT`, `LRC`, `RICH_JSON`.

        Идентификаторы текста и поставщика есть в :class:`yandex_music.TrackLyrics`.

    Attributes:
        id (:obj:`str`): Уникальный идентификатор просмотра в формате UUID.
        track_id (:obj:`str`): Уникальный идентификатор трека.
        lyric_id (:obj:`int`, optional): Уникальный идентификатор текста.
        external_lyric_id (:obj:`str`, optional): Уникальный идентификатор текста у поставщика.
        major_id (:obj:`int`, optional): Уникальный идентификатор поставщика текста.
        lyric_format (:obj:`str`, optional): Формат текста.
        album_id (:obj:`str`, optional): Уникальный идентификатор альбома.
        playlist_id (:obj:`str`, optional): Уникальный идентификатор плейлиста вида `uid:kind`.
        major_label_clicks (:obj:`int`, optional): Количество нажатий на название поставщика.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: str
    track_id: str
    lyric_id: Optional[int] = None
    external_lyric_id: Optional[str] = None
    major_id: Optional[int] = None
    lyric_format: Optional[str] = None
    album_id: Optional[str] = None
    playlist_id: Optional[str] = None
    major_label_clicks: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.track_id, self.lyric_id)
