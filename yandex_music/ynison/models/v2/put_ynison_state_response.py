"""Модель PutYnisonStateResponse."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import STRING, first_set, wire
from yandex_music.ynison.models.v2.active_device_update import ActiveDeviceUpdate
from yandex_music.ynison.models.v2.device_states_update import DeviceStatesUpdate
from yandex_music.ynison.models.v2.full_state import FullState
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.player_command import PlayerCommand
from yandex_music.ynison.models.v2.player_state_command import PlayerStateCommand


@dataclass
class PutYnisonStateResponse(YnisonV2Message):
    """Сообщение от сервера к клиенту.

    Attributes:
        full_state (:obj:`yandex_music.ynison.models.v2.FullState`, optional):
            Полное состояние с сервера. Входит в oneof ``event``.
        forwarded_player_command (:obj:`yandex_music.ynison.models.v2.PlayerCommand`, optional):
            Команда от пассивного активному. Входит в oneof ``event``.
        forwarded_player_state_command (:obj:`yandex_music.ynison.models.v2.PlayerStateCommand`, optional):
            Обновление состояния от активного клиента. Входит в oneof ``event``.
        device_states_update (:obj:`yandex_music.ynison.models.v2.DeviceStatesUpdate`, optional):
            Изменение состояния одного или нескольких устройств. Входит в oneof ``event``.
        active_device_update (:obj:`yandex_music.ynison.models.v2.ActiveDeviceUpdate`, optional):
            Изменился активный девайс. Входит в oneof ``event``.
        rid (:obj:`str`): Идентификатор запроса для отладки.
    """

    full_state: Optional[FullState] = field(default=None, metadata=wire(MessageCodec(FullState), oneof='event'))
    forwarded_player_command: Optional[PlayerCommand] = field(
        default=None, metadata=wire(MessageCodec(PlayerCommand), oneof='event')
    )
    forwarded_player_state_command: Optional[PlayerStateCommand] = field(
        default=None, metadata=wire(MessageCodec(PlayerStateCommand), oneof='event')
    )
    device_states_update: Optional[DeviceStatesUpdate] = field(
        default=None, metadata=wire(MessageCodec(DeviceStatesUpdate), oneof='event')
    )
    active_device_update: Optional[ActiveDeviceUpdate] = field(
        default=None, metadata=wire(MessageCodec(ActiveDeviceUpdate), oneof='event')
    )
    rid: str = field(default='', metadata=wire(STRING))

    @property
    def event(
        self,
    ) -> Optional[Union[FullState, PlayerCommand, PlayerStateCommand, DeviceStatesUpdate, ActiveDeviceUpdate]]:
        """Заполненное поле из oneof ``event``.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(
            self.full_state,
            self.forwarded_player_command,
            self.forwarded_player_state_command,
            self.device_states_update,
            self.active_device_update,
        )
