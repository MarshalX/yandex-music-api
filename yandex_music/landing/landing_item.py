from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, LandingItemData, LandingItemStyle


@model
class LandingItem(YandexMusicModel):
    """Класс, представляющий элемент блока лендинга.

    Note:
        Известные значения поля `type`: `playlist_item`, `liked_playlist_item`, `personal_playlist_item`, `album_item`,
        `presaved_album_item`, `chart_album_item`, `non_music_album_item`, `artist_item`, `track_item`, `mix`,
        `mix_card_item`, `clip`, `clip_item`, `wave_item`, `wave_agent_item`, `query_to_vibe_item`, `liked_wave_item`,
        `wave_room_item`, `menu_item`, `generative_station_item`.

        Для `generative_station_item` поле `data` пустое, заполняются `title`, `station_id`, `image_url` и `style`.

    Attributes:
        type (:obj:`str`, optional): Тип элемента.
        data (:obj:`yandex_music.LandingItemData`, optional): Данные элемента.
        title (:obj:`str`, optional): Название станции.
        station_id (:obj:`str`, optional): Идентификатор станции.
        image_url (:obj:`str`, optional): Ссылка на изображение станции.
        style (:obj:`yandex_music.LandingItemStyle`, optional): Оформление станции.
        like_timestamp (:obj:`str`, optional): Дата и время отметки «Мне нравится».
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['LandingItemData'] = None
    title: Optional[str] = None
    station_id: Optional[str] = None
    image_url: Optional[str] = None
    style: Optional['LandingItemStyle'] = None
    like_timestamp: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data, self.station_id)
