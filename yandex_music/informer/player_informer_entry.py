from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PlayerInformer, PlayerInformerAnalytics


@model
class PlayerInformerEntry(YandexMusicModel):
    """Класс, представляющий информер для трека из запроса.

    Attributes:
        index_in_batch (:obj:`int`, optional): Номер трека в запросе.
        artist_id (:obj:`str`, optional): Уникальный идентификатор исполнителя.
        informer (:obj:`yandex_music.PlayerInformer`, optional): Информер.
        error (:obj:`str`, optional): Ошибка.
        analytics_payload (:obj:`yandex_music.PlayerInformerAnalytics`, optional): Данные для аналитики.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    index_in_batch: Optional[int] = None
    artist_id: Optional[str] = None
    informer: Optional['PlayerInformer'] = None
    error: Optional[str] = None
    analytics_payload: Optional['PlayerInformerAnalytics'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.index_in_batch, self.artist_id, self.informer)
