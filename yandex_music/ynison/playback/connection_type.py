import enum


class ConnectionType(enum.Enum):
    """Тип подключения устройства.

    Attributes:
        STANDARD: Обычное устройство: видно в списке, управляет другими и управляется ими.
        PRIVATE_GROUP: Отдельная группа, в которой устройство всегда активно и не видит остальных.
        SPECTATOR: Пульт, который не показывается в списке устройств и не может стать активным.
    """

    STANDARD = 'standard'
    PRIVATE_GROUP = 'private_group'
    SPECTATOR = 'spectator'
