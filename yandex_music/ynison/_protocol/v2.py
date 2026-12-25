"""Адаптер второй версии протокола.

Активное устройство сообщает о своём состоянии, остальные отправляют ему команды.
"""

from dataclasses import replace
from typing import Dict, Optional, Sequence, Tuple

from typing_extensions import override

from yandex_music.ynison import messages
from yandex_music.ynison._core.commands import Command
from yandex_music.ynison._core.commands.set_speed import is_valid_speed
from yandex_music.ynison._protocol.base import Payload, ProtocolAdapter
from yandex_music.ynison._protocol.device_snapshot import DeviceSnapshot
from yandex_music.ynison._protocol.interception import Interception
from yandex_music.ynison._protocol.playback_speed import decode_speed
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison._protocol.v2_commands import decode_command, encode_command
from yandex_music.ynison._protocol.v2_queue import (
    decode_options,
    decode_queue,
    encode_fallback_meta,
    encode_options,
    encode_queue,
)
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import (
    Capability,
    ConnectionType,
    DeviceType,
    ItemType,
    PlaybackDevice,
    PlaybackState,
    PlaybackStatus,
    QueueType,
    StateVersion,
)

_TARGET_API_VERSION = '0.0.1'
_CONNECTION_TYPES = {
    ConnectionType.STANDARD: v2.ConnectionType.STANDARD,
    ConnectionType.PRIVATE_GROUP: v2.ConnectionType.PRIVATE_GROUP,
    ConnectionType.SPECTATOR: v2.ConnectionType.SPECTATOR,
}


class V2Adapter(ProtocolAdapter):
    """Переводит публичную модель в сообщения :mod:`yandex_music.ynison.models.v2`."""

    service = 'ynison_state.v2.YnisonStateService/PutYnisonState'
    capabilities = frozenset(Capability) - {Capability.PLAY_QUEUE}
    forwards_commands = True
    has_shared_version = True
    needs_activation = True
    confirms_volume = False
    confirms_actions = False

    @override
    def new_version(self, device_id: str, now_ms: int) -> StateVersion:
        return StateVersion(id=messages.generate_request_id(), device_id=device_id, timestamp_ms=now_ms)

    @override
    def decode(self, data: Dict[str, object], now_ms: int) -> ServerUpdate:
        response = v2.PutYnisonStateResponse.from_dict(data)

        return replace(self._decode_event(response, now_ms), rid=response.rid)

    def _decode_event(self, response: v2.PutYnisonStateResponse, now_ms: int) -> ServerUpdate:
        event = response.event

        if isinstance(event, v2.FullState):
            return _decode_full_state(response, event, now_ms)
        if isinstance(event, v2.ActiveDeviceUpdate) and event.full_state is not None:
            return replace(_decode_full_state(response, event.full_state, now_ms), is_handover=True)
        if isinstance(event, v2.PlayerStateCommand):
            return _decode_state_command(response, event, now_ms)
        if isinstance(event, v2.PlayerCommand):
            return ServerUpdate(
                command=decode_command(event), expected_revision=event.expected_revision, message=response
            )
        if isinstance(event, v2.DeviceStatesUpdate):
            return ServerUpdate(devices=_decode_devices(event.devices), is_partial_devices=True, message=response)

        return ServerUpdate(message=response)

    @override
    def encode_connect(self, device: DeviceSnapshot, state: Optional[PlaybackState], action_ms: int) -> Payload:
        profile = device.profile

        if state is None:
            version = self.new_version(device.id, action_ms)
            state = PlaybackState(status=PlaybackStatus(version=version))

        state = replace(state, status=_limit_status(state))
        state, action_ms = _rewind_to_action(state, action_ms)
        snapshot = v2.DeviceSnapshot(
            info=v2.DeviceInfo(
                device_id=device.id,
                title=profile.title,
                type=v2.DeviceType(int(profile.type)),
                app_name=profile.app_name,
                app_version=profile.app_version,
            ),
            capabilities=v2.DeviceCapabilities(
                can_be_player=profile.can_be_player,
                can_be_remote_controller=profile.can_be_remote_controller,
                can_be_volume_controlled=profile.volume_steps > 0,
            ),
            volume_info=v2.DeviceVolume(volume=device.volume),
            connection_type=_CONNECTION_TYPES[profile.connection_type],
            is_currently_active=device.is_active or profile.connection_type is ConnectionType.PRIVATE_GROUP,
        )
        command = v2.ConnectCommand(
            player_state_snapshot=v2.PlayerStateSnapshot(
                state=_encode_player_state(state), version=_encode_version(state, action_ms)
            ),
            device_snapshot=snapshot,
        )

        return _encode_request(v2.PutYnisonStateRequest(connect_command=command))

    @override
    def encode_status(self, state: PlaybackState, action_ms: int) -> Payload:
        command = v2.PlayerStateCommand(
            update_playing_status=_encode_status(state), version=_encode_version(state, action_ms)
        )

        return _encode_request(v2.PutYnisonStateRequest(player_state_command=command))

    @override
    def encode_options(self, state: PlaybackState, action_ms: int) -> Payload:
        command = v2.PlayerStateCommand(update_options=encode_options(state), version=_encode_version(state, action_ms))

        return _encode_request(v2.PutYnisonStateRequest(player_state_command=command))

    @override
    def encode_state(self, state: PlaybackState, action_ms: int, interception: Interception) -> Payload:
        command = v2.PlayerStateCommand(
            update_state=_encode_player_state(state), version=_encode_version(state, action_ms)
        )

        return _encode_request(v2.PutYnisonStateRequest(player_state_command=command))

    @override
    def encode_command(self, command: Command, revision: str) -> Payload:
        return _encode_request(v2.PutYnisonStateRequest(player_command=encode_command(command, revision)))

    @override
    def encode_volume(self, device_id: str, volume: float, version: StateVersion, action_ms: int) -> Payload:
        command = v2.VolumeCommand(device_id=device_id, volume_info=v2.DeviceVolume(volume=volume))

        return _encode_request(v2.PutYnisonStateRequest(volume_command=command))

    @override
    def encode_active_device(self, device_id: Optional[str], action_ms: int) -> Payload:
        command = v2.ActiveDeviceCommand(device_id=device_id)

        return _encode_request(v2.PutYnisonStateRequest(active_device_command=command))

    @override
    def encode_session_params(self, mute_events_if_passive: bool, action_ms: int) -> Payload:
        command = v2.SessionParamsCommand(mute_events_if_passive=mute_events_if_passive)

        return _encode_request(v2.PutYnisonStateRequest(session_params_command=command))


def _decode_full_state(response: v2.PutYnisonStateResponse, message: v2.FullState, now_ms: int) -> ServerUpdate:
    snapshot = message.player_state
    state = snapshot.state if snapshot is not None else None
    version = _decode_version(snapshot.version if snapshot is not None else None)
    status = state.playing_status if state is not None else None
    active_device_id = message.active_device_id if message.active_device_id != '' else None

    return ServerUpdate(
        status=_decode_status(status, version, version.timestamp_ms, now_ms) if status is not None else None,
        queue=decode_queue(state, version) if state is not None and state.queue is not None else None,
        devices=_decode_devices(message.devices),
        has_active_device=True,
        active_device_id=active_device_id,
        is_disconnect_pause=active_device_id is None and status is not None and status.paused,
        message=response,
        player_message=state,
    )


def _decode_state_command(
    response: v2.PutYnisonStateResponse, message: v2.PlayerStateCommand, now_ms: int
) -> ServerUpdate:
    version = _decode_version(message.version)

    if message.update_playing_status is not None:
        status = _decode_status(message.update_playing_status, version, now_ms, now_ms)

        return ServerUpdate(status=status, message=response)

    if message.update_options is not None:
        return ServerUpdate(options=decode_options(message.update_options, version), message=response)

    if message.update_state is not None:
        state = message.update_state
        status = state.playing_status

        return ServerUpdate(
            status=_decode_status(status, version, now_ms, now_ms) if status is not None else None,
            queue=decode_queue(state, version) if state.queue is not None else None,
            message=response,
            player_message=state,
        )

    return ServerUpdate(message=response)


def _decode_status(message: v2.PlayingStatus, version: StateVersion, sent_ms: int, now_ms: int) -> PlaybackStatus:
    sent = PlaybackStatus(
        position_ms=message.progress_ms,
        duration_ms=message.duration_ms,
        paused=message.paused,
        speed=decode_speed(message.playback_speed),
        timestamp_ms=sent_ms,
    )

    return PlaybackStatus(
        position_ms=sent.get_position_ms(now_ms),
        duration_ms=sent.duration_ms,
        paused=sent.paused,
        speed=sent.speed,
        timestamp_ms=now_ms,
        version=version,
        raw=message,
    )


def _decode_version(message: Optional[v2.PlayerStateVersion]) -> StateVersion:
    if message is None:
        return StateVersion()

    return StateVersion(id=message.revision, timestamp_ms=message.action_timestamp_ms)


def _decode_devices(devices: Sequence[v2.Device]) -> Tuple[PlaybackDevice, ...]:
    return tuple(_decode_device(device) for device in devices)


def _decode_device(message: v2.Device) -> PlaybackDevice:
    info = message.info if message.info is not None else v2.DeviceInfo()
    capabilities = message.capabilities if message.capabilities is not None else v2.DeviceCapabilities()
    is_known_type = info.type is not v2.DeviceType.UNRECOGNIZED

    return PlaybackDevice(
        id=info.device_id,
        title=info.title,
        type=DeviceType(info.type.value) if is_known_type else DeviceType.UNSPECIFIED,
        app_name=info.app_name,
        app_version=info.app_version,
        can_be_player=capabilities.can_be_player,
        can_be_remote_controller=capabilities.can_be_remote_controller,
        can_be_volume_controlled=capabilities.can_be_volume_controlled,
        volume=message.volume_info.volume if message.volume_info is not None else 0.0,
        is_offline=message.is_offline,
    )


def _encode_version(state: PlaybackState, action_ms: int) -> v2.PlayerStateVersion:
    return v2.PlayerStateVersion(revision=state.status.version.id, action_timestamp_ms=action_ms)


def _rewind_to_action(state: PlaybackState, action_ms: int) -> Tuple[PlaybackState, int]:
    """Приводит позицию ко времени последнего действия: получатель отсчитывает её от этого времени."""
    status = state.status
    if status.paused or status.speed <= 0 or status.timestamp_ms <= action_ms:
        return state, action_ms

    started_ms = status.timestamp_ms - int(status.position_ms / status.speed)
    action_ms = max(action_ms, started_ms)
    position_ms = max(0, status.position_ms - int((status.timestamp_ms - action_ms) * status.speed))

    return replace(state, status=replace(status, position_ms=position_ms, timestamp_ms=action_ms)), action_ms


def _encode_player_state(state: PlaybackState) -> v2.PlayerState:
    base = state.raw if isinstance(state.raw, v2.PlayerState) else v2.PlayerState()

    return base.evolve(
        playing_status=_encode_status(state),
        queue=encode_queue(state.queue),
        options=encode_options(state),
        fallback_meta=encode_fallback_meta(state),
    )


def _encode_status(state: PlaybackState) -> v2.PlayingStatus:
    status = _limit_status(state)
    base = status.raw if isinstance(status.raw, v2.PlayingStatus) else v2.PlayingStatus()

    return base.evolve(
        progress_ms=status.position_ms,
        duration_ms=status.duration_ms,
        paused=status.paused,
        playback_speed=status.speed,
    )


def _limit_status(state: PlaybackState) -> PlaybackStatus:
    """Готовит статус к отправке: на позицию больше длительности сервер отвечает ошибкой и закрывает соединение."""
    status = state.status
    item = state.current_item
    is_unknown_queue = state.queue.type is QueueType.UNKNOWN
    is_sent = item is not None and state.queue.type is not QueueType.LOCAL_TRACKS
    is_measured = is_unknown_queue or (is_sent and item is not None and item.type is not ItemType.INFINITE)
    duration_ms = max(0, status.duration_ms) if is_measured else 0

    return replace(
        status,
        position_ms=min(max(0, status.position_ms), duration_ms),
        duration_ms=duration_ms,
        speed=status.speed if is_valid_speed(status.speed) else 1.0,
    )


def _encode_request(request: v2.PutYnisonStateRequest) -> Payload:
    request.rid = messages.generate_request_id()
    request.activity_interception_type = v2.ActivityInterceptionType.DO_NOT_INTERCEPT_BY_DEFAULT
    request.target_api_version = v2.ApiVersion(version=_TARGET_API_VERSION)

    return dict(request.to_dict())
