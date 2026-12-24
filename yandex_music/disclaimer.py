from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DisclaimerInfo
    from yandex_music.foreign_agent import ForeignAgent


@model
class Disclaimer(YandexMusicModel):
    """Класс, представляющий дисклеймер.

    Attributes:
        foreign_agent (:obj:`yandex_music.ForeignAgent`, optional): Информация о статусе иноагента.
        modal (:obj:`yandex_music.DisclaimerInfo`, optional): Содержимое окна с описанием дисклеймера.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    foreign_agent: Optional['ForeignAgent'] = None
    modal: Optional['DisclaimerInfo'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.foreign_agent, self.modal)
