from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DisclaimerDetails


@model
class DisclaimerInfo(YandexMusicModel):
    """Класс, представляющий описание дисклеймера из справочника.

    Note:
        Известные значения поля ``reason``: ``legal``, ``policy``, ``unsafe``.

        На идентификаторы из справочника ссылаются поля ``disclaimers`` треков, альбомов и артистов.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор дисклеймера.
        type (:obj:`str`, optional): Тип дисклеймера.
        reason (:obj:`str`, optional): Причина показа дисклеймера.
        title (:obj:`str`, optional): Заголовок.
        description (:obj:`str`, optional): Описание.
        details (:obj:`yandex_music.DisclaimerDetails`, optional): Подробности.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    type: Optional[str] = None
    reason: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    details: Optional['DisclaimerDetails'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id,)
