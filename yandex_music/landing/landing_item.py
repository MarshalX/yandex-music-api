from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, LandingItemData


@model
class LandingItem(YandexMusicModel):
    """Класс, представляющий элемент блока лендинга.

    Note:
        Известные значения поля `type`: `playlist_item`, `liked_playlist_item`, `personal_playlist_item`, `album_item`,
        `chart_album_item`, `non_music_album_item`, `artist_item`, `track_item`, `mix_card_item`.

    Attributes:
        type (:obj:`str`, optional): Тип элемента.
        data (:obj:`yandex_music.LandingItemData`, optional): Данные элемента.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['LandingItemData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
