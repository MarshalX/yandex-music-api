from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WordsViewedBigCard(YandexMusicModel):
    """Класс, представляющий просмотренные большие карточки.

    Attributes:
        card_id (:obj:`str`, optional): Уникальный идентификатор карточки.
        big_card_ids (:obj:`list` из :obj:`str`, optional): Уникальные идентификаторы больших карточек.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    card_id: Optional[str] = None
    big_card_ids: Optional[List[str]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.card_id, self.big_card_ids)
