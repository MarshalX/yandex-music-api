from typing import TYPE_CHECKING, Dict, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, JSONType


@model
class DynamicPageTriggerMeta(YandexMusicModel):
    """Класс, представляющий метаданные триггера динамической страницы.

    Note:
        Известные значения поля ``notification_id``: ``barBellow``, ``fullscreen``.

    Attributes:
        notification_id (:obj:`str`, optional): Место показа в веб-версии.
        ui_type (:obj:`str`, optional): Вид интерфейса.
        has_tab_dot (:obj:`bool`, optional): Показывать ли точку на вкладке.
        show_after (:obj:`int`, optional): Время, начиная с которого можно показывать.
        show_before (:obj:`int`, optional): Время, до которого можно показывать.
        my_vibe_launch_communication_delay_ms (:obj:`str`, optional): Задержка показа при запуске Моей волны в
            миллисекундах.
        is_one_time_communication (:obj:`bool`, optional): Показывается ли коммуникация один раз.
        mission_control (:obj:`dict`, optional): Исходные настройки коммуникации.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    notification_id: Optional[str] = None
    ui_type: Optional[str] = None
    has_tab_dot: Optional[bool] = None
    show_after: Optional[int] = None
    show_before: Optional[int] = None
    my_vibe_launch_communication_delay_ms: Optional[str] = None
    is_one_time_communication: Optional[bool] = None
    mission_control: Optional[Dict[str, 'JSONType']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.notification_id, self.ui_type)
