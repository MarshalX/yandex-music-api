from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WaveAnimations(YandexMusicModel):
    """Класс, представляющий анимации волны.

    Attributes:
        collection_animation (:obj:`str`, optional): Ссылка на анимацию коллекции.
        personal_playlists_animation (:obj:`str`, optional): Ссылка на анимацию персональных плейлистов.
        personal_background_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        square_agent_animation (:obj:`str`, optional): Ссылка на квадратную анимацию агента.
        circle_agent_animation (:obj:`str`, optional): Ссылка на круглую анимацию агента.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    collection_animation: Optional[str] = None
    personal_playlists_animation: Optional[str] = None
    personal_background_image_url: Optional[str] = None
    square_agent_animation: Optional[str] = None
    circle_agent_animation: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.collection_animation,
            self.personal_playlists_animation,
            self.personal_background_image_url,
            self.square_agent_animation,
            self.circle_agent_animation,
        )
