from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WordsCard


@model
class WordsCardEntry(YandexMusicModel):
    """Класс, представляющий карточку с оценкой.

    Note:
        Известные значения поля `feedback_state`: `like`, `dislike`, `neutral`.

    Attributes:
        card (:obj:`yandex_music.WordsCard`, optional): Карточка.
        feedback_state (:obj:`str`, optional): Оценка пользователя.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    card: Optional['WordsCard'] = None
    feedback_state: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.card, self.feedback_state)
