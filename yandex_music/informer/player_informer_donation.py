from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ArtistDonationGoal, ClientType


@model
class PlayerInformerDonation(YandexMusicModel):
    """Класс, представляющий данные информера о сборе.

    Attributes:
        artist_id (:obj:`int`, optional): Уникальный идентификатор исполнителя.
        tip_url (:obj:`str`, optional): Ссылка на сбор.
        goal (:obj:`yandex_music.ArtistDonationGoal`, optional): Цель сбора.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artist_id: Optional[int] = None
    tip_url: Optional[str] = None
    goal: Optional['ArtistDonationGoal'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artist_id, self.tip_url)
