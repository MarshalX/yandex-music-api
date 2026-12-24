from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WaveBatchError, WaveBatchItem


@model
class WaveBatch(YandexMusicModel):
    """Класс, представляющий результат получения нескольких волн по сидам.

    Attributes:
        waves (:obj:`list` из :obj:`yandex_music.WaveBatchItem`, optional): Найденные волны.
        errors (:obj:`list` из :obj:`yandex_music.WaveBatchError`, optional): Ошибки по волнам, которые не удалось
            получить.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    waves: Optional[List['WaveBatchItem']] = None
    errors: Optional[List['WaveBatchError']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.waves, self.errors)
