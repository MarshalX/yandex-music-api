from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapBackground(YandexMusicModel):
    """Класс, представляющий фон слайда итогов.

    Attributes:
        bg_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        video_url (:obj:`str`, optional): Ссылка на видео.
        video_id (:obj:`str`, optional): Уникальный идентификатор видео.
        first_frame_thumb_hash (:obj:`str`, optional): Хеш миниатюры первого кадра.
        first_frame_video_url (:obj:`str`, optional): Ссылка на первый кадр видео.
        last_frame_video_url (:obj:`str`, optional): Ссылка на последний кадр видео.
        with_sound (:obj:`bool`, optional): Есть ли звук.
        with_personal_color (:obj:`bool`, optional): Используется ли персональный цвет.
        video_loop_enabled (:obj:`bool`, optional): Зациклено ли видео.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    bg_image_url: Optional[str] = None
    video_url: Optional[str] = None
    video_id: Optional[str] = None
    first_frame_thumb_hash: Optional[str] = None
    first_frame_video_url: Optional[str] = None
    last_frame_video_url: Optional[str] = None
    with_sound: Optional[bool] = None
    with_personal_color: Optional[bool] = None
    video_loop_enabled: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.bg_image_url, self.video_url)
