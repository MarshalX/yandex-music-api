from typing import TYPE_CHECKING, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WizardArtist, WizardGenre, WizardProgress


@model
class WizardInitialArtists(YandexMusicModel):
    """Класс, представляющий начальный набор исполнителей для выбора.

    Attributes:
        artists (:obj:`list` из :obj:`yandex_music.WizardArtist`, optional): Исполнители.
        genres (:obj:`list` из :obj:`yandex_music.WizardGenre`, optional): Жанры.
        liked_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Идентификаторы выбранных исполнителей.
        progress (:obj:`yandex_music.WizardProgress`, optional): Прогресс выбора.
        pumpkin (:obj:`bool`, optional): TODO.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artists: Optional[List['WizardArtist']] = None
    genres: Optional[List['WizardGenre']] = None
    liked_artists: Optional[List[Union[str, int]]] = None
    progress: Optional['WizardProgress'] = None
    pumpkin: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artists, self.genres, self.liked_artists)
