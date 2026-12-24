from typing import TYPE_CHECKING, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WizardArtist, WizardGenre, WizardProgress


@model
class WizardSimilarArtists(YandexMusicModel):
    """Класс, представляющий исполнителей, похожих на показанных или выбранных.

    Attributes:
        artists (:obj:`list` из :obj:`yandex_music.WizardArtist`, optional): Исполнители.
        liked_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Идентификаторы выбранных исполнителей.
        progress (:obj:`yandex_music.WizardProgress`, optional): Прогресс выбора.
        pumpkin (:obj:`bool`, optional): TODO.
        genres (:obj:`list` из :obj:`yandex_music.WizardGenre`, optional): Все жанры выбора.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artists: Optional[List['WizardArtist']] = None
    liked_artists: Optional[List[Union[str, int]]] = None
    progress: Optional['WizardProgress'] = None
    pumpkin: Optional[bool] = None
    genres: Optional[List['WizardGenre']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artists, self.liked_artists)
