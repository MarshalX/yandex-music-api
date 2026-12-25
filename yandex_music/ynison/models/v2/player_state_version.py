"""Модель PlayerStateVersion."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import INT64, STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PlayerStateVersion(YnisonV2Message):
    """Метаданные конкретной версии полного состояния плеера.

    Attributes:
        revision (:obj:`str`):
            Уникальный идентификатор текущей версии состояния. Используется для equality, CAS и дедупликации.
        action_timestamp_ms (:obj:`int`):
            Время последнего изменения в плеере в миллисекундах. Формируется по времени отправляющей стороны. Будет
            использоваться для отладки и, в редких сценариях, для выбора из нескольких такого состояния, которое
            относится к наиболее позднему действию. Допустимо отправить 0, если нет знания о последнем действии
            пользователя, и понятно, что текущее состояние не имеет препочтительной приоритетности. Пример сценария для
            отправки "0": это новое устройство при первой инициализации или после сброса и пользователь еще не совершал
            действий.
    """

    revision: str = field(default='', metadata=wire(STRING))
    action_timestamp_ms: int = field(default=0, metadata=wire(INT64))
