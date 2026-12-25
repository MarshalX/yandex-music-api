import enum


class ConnectionState(enum.Enum):
    """Состояние подключения к Ynison.

    Attributes:
        DISCONNECTED: Клиент не запущен.
        CONNECTING: Идёт подключение или переподключение.
        PASSIVE: Подключён, звук играет другое устройство или никакое.
        ACTIVE: Подключён, звук играет это устройство.
    """

    DISCONNECTED = 'disconnected'
    CONNECTING = 'connecting'
    PASSIVE = 'passive'
    ACTIVE = 'active'
