from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PlayerInformerEntry


@model
class PlayerInformers(YandexMusicModel):
    """Класс, представляющий информеры плеера.

    Attributes:
        informers (:obj:`list` из :obj:`yandex_music.PlayerInformerEntry`, optional): Информеры.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    informers: Optional[List['PlayerInformerEntry']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.informers,)
