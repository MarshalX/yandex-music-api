from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WaveId(YandexMusicModel):
    """Класс, представляющий идентификатор волны.

    Note:
        Волна однозначно задаётся набором сидов.

    Attributes:
        seeds (:obj:`list` из :obj:`str`, optional): Сиды волны (например, `artist:12345`).
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    seeds: Optional[List[str]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.seeds,)
