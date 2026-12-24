from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Playlist, Track


@model
class NewEpisodesEntity(YandexMusicModel):
    """Класс, представляющий содержимое блока новых выпусков.

    Note:
        Известные значения поля `type`: `playlist`.

    Attributes:
        type (:obj:`str`, optional): Тип содержимого.
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист с выпусками.
        track (:obj:`yandex_music.Track`, optional): Выпуск подкаста.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    playlist: Optional['Playlist'] = None
    track: Optional['Track'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.playlist, self.track)
