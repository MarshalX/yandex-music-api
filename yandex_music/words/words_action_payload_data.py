from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WordsActionPayloadData(YandexMusicModel):
    """Класс, представляющий данные действия карточки со словами.

    Attributes:
        replica_text (:obj:`str`, optional): Текст реплики.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    replica_text: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.replica_text,)
