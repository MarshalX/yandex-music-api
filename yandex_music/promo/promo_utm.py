from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PromoUtm(YandexMusicModel):
    """Класс, представляющий рекламные метки.

    Attributes:
        utm_source (:obj:`str`, optional): Источник.
        utm_medium (:obj:`str`, optional): Канал.
        utm_campaign (:obj:`str`, optional): Кампания.
        utm_group (:obj:`str`, optional): Группа.
        utm_content (:obj:`str`, optional): Содержание.
        utm_term (:obj:`str`, optional): Ключевое слово.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    utm_group: Optional[str] = None
    utm_content: Optional[str] = None
    utm_term: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.utm_source, self.utm_medium, self.utm_campaign)
