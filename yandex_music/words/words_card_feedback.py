from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WordsCardFeedback(YandexMusicModel):
    """Класс, представляющий оценку карточки.

    Note:
        Известные значения поля `feedback_state`: `like`, `dislike`, `neutral`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор карточки.
        big_card_id (:obj:`str`, optional): Уникальный идентификатор большой карточки.
        feedback_state (:obj:`str`, optional): Оценка.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    big_card_id: Optional[str] = None
    feedback_state: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.big_card_id, self.feedback_state)
