from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SplashScreenData, SplashScreenRule


@model
class SplashScreen(YandexMusicModel):
    """Класс, представляющий заставку приложения.

    Attributes:
        screen_id (:obj:`str`, optional): Уникальный идентификатор экрана.
        data (:obj:`yandex_music.SplashScreenData`, optional): Содержимое заставки.
        rule (:obj:`yandex_music.SplashScreenRule`, optional): Правило показа.
        duration_ms (:obj:`int`, optional): Длительность показа в миллисекундах.
        is_vibration_enabled (:obj:`bool`, optional): Включена ли вибрация.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    screen_id: Optional[str] = None
    data: Optional['SplashScreenData'] = None
    rule: Optional['SplashScreenRule'] = None
    duration_ms: Optional[int] = None
    is_vibration_enabled: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.screen_id,)
