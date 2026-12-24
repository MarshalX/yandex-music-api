from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WizardCoordinate


@model
class WizardSelectedArtist(YandexMusicModel):
    """Класс, представляющий исполнителя в запросе похожих исполнителей.

    Note:
        Для ячеек, которые нужно заполнить, передавайте `id` = `-1`.

    Attributes:
        id (:obj:`str`): Уникальный идентификатор исполнителя.
        coordinate (:obj:`yandex_music.WizardCoordinate`): Положение в сетке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: str
    coordinate: 'WizardCoordinate'
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.coordinate)
