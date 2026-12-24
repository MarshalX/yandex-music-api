from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WizardGenre


@model
class FeedWizardGenres(YandexMusicModel):
    """Класс, представляющий жанры для выбора любимых исполнителей.

    Attributes:
        genres (:obj:`list` из :obj:`yandex_music.WizardGenre`, optional): Жанры.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    genres: Optional[List['WizardGenre']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.genres,)
