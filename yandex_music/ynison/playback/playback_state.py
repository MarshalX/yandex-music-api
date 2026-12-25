from dataclasses import dataclass, field
from typing import Optional, Tuple

from yandex_music.ynison.playback.playback_device import PlaybackDevice
from yandex_music.ynison.playback.playback_status import PlaybackStatus
from yandex_music.ynison.playback.queue import Queue
from yandex_music.ynison.playback.queue_item import QueueItem


@dataclass(frozen=True)
class PlaybackState:
    """Класс, представляющий состояние воспроизведения.

    Не зависит от версии протокола.

    Attributes:
        queue (:obj:`yandex_music.ynison.playback.Queue`): Очередь.
        status (:obj:`yandex_music.ynison.playback.PlaybackStatus`): Статус воспроизведения.
        devices (:obj:`tuple` из :obj:`yandex_music.ynison.playback.PlaybackDevice`): Устройства в сессии.
        active_device_id (:obj:`str`, optional): Идентификатор устройства, которое играет звук.
        raw (:obj:`object`, optional): Исходное сообщение протокола. Нужно, чтобы вернуть серверу неизвестные поля.
    """

    queue: Queue = field(default_factory=Queue)
    status: PlaybackStatus = field(default_factory=PlaybackStatus)
    devices: Tuple[PlaybackDevice, ...] = ()
    active_device_id: Optional[str] = None
    raw: Optional[object] = field(default=None, repr=False, compare=False)

    @property
    def current_item(self) -> Optional[QueueItem]:
        """Текущий элемент очереди или :obj:`None`, если она пуста."""
        return self.queue.current_item

    @property
    def active_device(self) -> Optional[PlaybackDevice]:
        """Активное устройство или :obj:`None`, если его нет."""
        if self.active_device_id is None:
            return None

        return self.get_device(self.active_device_id)

    def get_device(self, device_id: str) -> Optional[PlaybackDevice]:
        """Возвращает устройство по идентификатору.

        Args:
            device_id: Идентификатор устройства.

        Returns:
            :obj:`yandex_music.ynison.playback.PlaybackDevice` | :obj:`None`: Устройство
                или :obj:`None`, если его нет в сессии.
        """
        return next((device for device in self.devices if device.id == device_id), None)
