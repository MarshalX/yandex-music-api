from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, InfiniteFeedEntity


@model
class InfiniteFeedRow(YandexMusicModel):
    """Класс, представляющий ряд бесконечной ленты.

    Attributes:
        row_id (:obj:`str`, optional): Уникальный идентификатор ряда.
        type (:obj:`str`, optional): Тип ряда.
        type_for_from (:obj:`str`, optional): Откуда начато воспроизведение.
        title (:obj:`str`, optional): Заголовок.
        entities (:obj:`list` из :obj:`yandex_music.InfiniteFeedEntity`, optional): Содержимое.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    row_id: Optional[str] = None
    type: Optional[str] = None
    type_for_from: Optional[str] = None
    title: Optional[str] = None
    entities: Optional[List['InfiniteFeedEntity']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.row_id, self.type)
