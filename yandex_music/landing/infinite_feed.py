from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, InfiniteFeedRow


@model
class InfiniteFeed(YandexMusicModel):
    """Класс, представляющий партию бесконечной ленты.

    Attributes:
        batch_number (:obj:`int`, optional): Номер партии.
        has_next_batch (:obj:`bool`, optional): Есть ли следующая партия.
        rows (:obj:`list` из :obj:`yandex_music.InfiniteFeedRow`, optional): Ряды.
        pumpkin (:obj:`bool`, optional): Используется ли запасной ответ.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    batch_number: Optional[int] = None
    has_next_batch: Optional[bool] = None
    rows: Optional[List['InfiniteFeedRow']] = None
    pumpkin: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.batch_number, self.rows)
