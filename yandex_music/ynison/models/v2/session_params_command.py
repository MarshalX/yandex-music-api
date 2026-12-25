"""Модель SessionParamsCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import BOOL, EnumCodec, wire
from yandex_music.ynison.models.v2.connection_type import ConnectionType
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class SessionParamsCommand(YnisonV2Message):
    """Команда изменения поведения сервера в отношении устройства в рамках сессии.

    Команда не является patch. Параметры действуют до переподключения и сбрасываются при создании новой сессии.

    Attributes:
        mute_events_if_passive (:obj:`bool`):
            Пока устройство находится в пассивном режиме, оно не будет получать с сервера новые события. Флаг
            сбрасывается, если текущее устройство становится активным. Устройство обязательно получит сообщение о том,
            что стало активным. Значение false возобновляет отправку событий пассивному устройству. Если текущее
            устройство активно, этот флаг не может быть установлен в true и будет проигнорирован.
        connection_type (:obj:`yandex_music.ynison.models.v2.ConnectionType`):
            Новый тип подключения текущей сессии. ``UNSPECIFIED_TYPE`` означает, что текущий тип подключения нужно
            сохранить. Остальные значения применяются только при допустимом переходе.
    """

    mute_events_if_passive: bool = field(default=False, metadata=wire(BOOL))
    connection_type: ConnectionType = field(
        default=ConnectionType.UNSPECIFIED_TYPE, metadata=wire(EnumCodec(ConnectionType))
    )
