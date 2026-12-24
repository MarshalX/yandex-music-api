from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WordsCardEntry


@model
class TrackWordsCards(YandexMusicModel):
    """Класс, представляющий карточки трека.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор трека.
        type (:obj:`str`, optional): Тип.
        cards (:obj:`list` из :obj:`yandex_music.WordsCardEntry`, optional): Карточки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    type: Optional[str] = None
    cards: Optional[List['WordsCardEntry']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.cards)
