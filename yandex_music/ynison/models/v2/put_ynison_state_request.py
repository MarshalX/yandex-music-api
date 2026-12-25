"""Модель PutYnisonStateRequest."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import STRING, EnumCodec, first_set, wire
from yandex_music.ynison.models.v2.active_device_command import ActiveDeviceCommand
from yandex_music.ynison.models.v2.activity_interception_type import ActivityInterceptionType
from yandex_music.ynison.models.v2.api_version import ApiVersion
from yandex_music.ynison.models.v2.connect_command import ConnectCommand
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.player_command import PlayerCommand
from yandex_music.ynison.models.v2.player_state_command import PlayerStateCommand
from yandex_music.ynison.models.v2.session_params_command import SessionParamsCommand
from yandex_music.ynison.models.v2.volume_command import VolumeCommand


@dataclass
class PutYnisonStateRequest(YnisonV2Message):
    """Сообщение от клиента к серверу.

    Пассивный клиент отправляет команды (player_command). Активный клиент отправляет команды обновления состояния
    (player_state). Любой клиент может отправлять VolumeCommand, ActiveDeviceCommand и т.д.

    Attributes:
        connect_command (:obj:`yandex_music.ynison.models.v2.ConnectCommand`, optional):
            Подключение/переподключение. Входит в oneof ``command``.
        player_state_command (:obj:`yandex_music.ynison.models.v2.PlayerStateCommand`, optional):
            Обновление состояния с активного устройства. Входит в oneof ``command``.
        player_command (:obj:`yandex_music.ynison.models.v2.PlayerCommand`, optional):
            Команда с пассивного. Входит в oneof ``command``.
        volume_command (:obj:`yandex_music.ynison.models.v2.VolumeCommand`, optional):
            Изменение громкости устройства. Входит в oneof ``command``.
        active_device_command (:obj:`yandex_music.ynison.models.v2.ActiveDeviceCommand`, optional):
            Изменение активного устройства. Входит в oneof ``command``.
        session_params_command (:obj:`yandex_music.ynison.models.v2.SessionParamsCommand`, optional):
            Изменение параметров сессии. Входит в oneof ``command``.
        rid (:obj:`str`):
            Идентификатор запроса. Создаётся клиентом и нужен для отладки. Если переданный rid содержит 10
            или меньше символов, то к нему в конце будет добавлен случайный суффикс.
        activity_interception_type (:obj:`yandex_music.ynison.models.v2.ActivityInterceptionType`):
            При необходимости определяет тактику перехвата активности устройством отправившим сообщение.
        target_api_version (:obj:`yandex_music.ynison.models.v2.ApiVersion`, optional): Версия контракта.
    """

    connect_command: Optional[ConnectCommand] = field(
        default=None, metadata=wire(MessageCodec(ConnectCommand), oneof='command')
    )
    player_state_command: Optional[PlayerStateCommand] = field(
        default=None, metadata=wire(MessageCodec(PlayerStateCommand), oneof='command')
    )
    player_command: Optional[PlayerCommand] = field(
        default=None, metadata=wire(MessageCodec(PlayerCommand), oneof='command')
    )
    volume_command: Optional[VolumeCommand] = field(
        default=None, metadata=wire(MessageCodec(VolumeCommand), oneof='command')
    )
    active_device_command: Optional[ActiveDeviceCommand] = field(
        default=None, metadata=wire(MessageCodec(ActiveDeviceCommand), oneof='command')
    )
    session_params_command: Optional[SessionParamsCommand] = field(
        default=None, metadata=wire(MessageCodec(SessionParamsCommand), oneof='command')
    )
    rid: str = field(default='', metadata=wire(STRING))
    activity_interception_type: ActivityInterceptionType = field(
        default=ActivityInterceptionType.DO_NOT_INTERCEPT_BY_DEFAULT, metadata=wire(EnumCodec(ActivityInterceptionType))
    )
    target_api_version: Optional[ApiVersion] = field(default=None, metadata=wire(MessageCodec(ApiVersion)))

    @property
    def command(
        self,
    ) -> Optional[
        Union[
            ConnectCommand, PlayerStateCommand, PlayerCommand, VolumeCommand, ActiveDeviceCommand, SessionParamsCommand
        ]
    ]:
        """Заполненное поле из oneof ``command``.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(
            self.connect_command,
            self.player_state_command,
            self.player_command,
            self.volume_command,
            self.active_device_command,
            self.session_params_command,
        )
