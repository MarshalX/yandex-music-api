from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RotorOfflineRecommender(YandexMusicModel):
    """Класс, представляющий данные офлайн-рекомендаций.

    Attributes:
        offline_recommender_source (:obj:`list` из :obj:`int`, optional): Данные для офлайн-рекомендаций.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    offline_recommender_source: Optional[List[int]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.offline_recommender_source,)
