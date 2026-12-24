from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapContentData, RecapDisclaimer


@model
class RecapContent(YandexMusicModel):
    """Класс, представляющий содержимое слайда итогов.

    Note:
        Известные значения поля `type`: `COMPOSITE_CONTENT_STORIES`, `FULLSCREEN_ENTITY_STORIES`, `STATS_STORIES`,
        `COLLAGE_STORIES`.

    Attributes:
        type (:obj:`str`, optional): Тип содержимого.
        data (:obj:`yandex_music.RecapContentData`, optional): Данные содержимого.
        disclaimer (:obj:`yandex_music.RecapDisclaimer`, optional): Предупреждение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['RecapContentData'] = None
    disclaimer: Optional['RecapDisclaimer'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
