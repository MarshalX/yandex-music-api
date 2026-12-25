from dataclasses import dataclass


@dataclass(frozen=True)
class StateVersion:
    """Класс, представляющий версию состояния.

    Attributes:
        id (:obj:`str`): Идентификатор версии. Пустая строка, если сервер его не прислал.
        device_id (:obj:`str`): Устройство, которое внесло изменение. Пустая строка, если неизвестно.
        timestamp_ms (:obj:`int`): Unix-время изменения в миллисекундах по часам автора. `0`, если неизвестно.
    """

    id: str = ''
    device_id: str = ''
    timestamp_ms: int = 0
