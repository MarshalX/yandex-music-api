from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WordsActionPayloadData


@model
class WordsActionPayload(YandexMusicModel):
    """Класс, представляющий дополнительное действие ссылки карточки со словами.

    Note:
        Известные значения поля `type`: `lumenSdk`.

    Attributes:
        type (:obj:`str`, optional): Тип действия.
        data (:obj:`yandex_music.WordsActionPayloadData`, optional): Данные действия.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['WordsActionPayloadData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
