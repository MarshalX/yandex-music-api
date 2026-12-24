from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Track


@model
class ArtistFamiliarWave(YandexMusicModel):
    """Класс, представляющий знакомые пользователю треки артиста из волны.

    Attributes:
        track_count (:obj:`int`, optional): Количество треков.
        tracks (:obj:`list` из :obj:`yandex_music.Track`, optional): Треки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_count: Optional[int] = None
    tracks: Optional[List['Track']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_count, self.tracks)
