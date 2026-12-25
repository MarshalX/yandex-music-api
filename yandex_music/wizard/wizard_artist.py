from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover, WizardCoordinate, WizardGenre


@model
class WizardArtist(YandexMusicModel):
    """Класс, представляющий исполнителя в сетке выбора.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор исполнителя.
        name (:obj:`str`, optional): Имя.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        coordinate (:obj:`yandex_music.WizardCoordinate`, optional): Положение в сетке.
        genres (:obj:`list` из :obj:`yandex_music.WizardGenre`, optional): Жанры.
        has_trailer (:obj:`bool`, optional): Есть ли трейлер.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    name: Optional[str] = None
    cover: Optional['Cover'] = None
    coordinate: Optional['WizardCoordinate'] = None
    genres: Optional[List['WizardGenre']] = None
    has_trailer: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.coordinate)
