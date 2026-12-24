import json
from typing import TYPE_CHECKING, Dict, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, JSONType


@model
class DivLayout(YandexMusicModel):
    """Класс, представляющий разметку экрана в формате DivKit.

    Note:
        Поля содержат исходный JSON. Его схему задаёт `DivKit <https://divkit.tech>`_, а не API Яндекс Музыки.

    Attributes:
        card (:obj:`dict`, optional): Карточка DivKit.
        templates (:obj:`dict`, optional): Шаблоны DivKit.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    card: Optional[Dict[str, 'JSONType']] = None
    templates: Optional[Dict[str, 'JSONType']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (json.dumps(self.card, sort_keys=True), json.dumps(self.templates, sort_keys=True))
