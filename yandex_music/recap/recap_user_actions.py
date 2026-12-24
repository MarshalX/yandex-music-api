from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapUserAction


@model
class RecapUserActions(YandexMusicModel):
    """Класс, представляющий действия при нажатиях во время перехода.

    Attributes:
        forward (:obj:`yandex_music.RecapUserAction`, optional): Действие при нажатии вперёд.
        backward (:obj:`yandex_music.RecapUserAction`, optional): Действие при нажатии назад.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    forward: Optional['RecapUserAction'] = None
    backward: Optional['RecapUserAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.forward, self.backward)
