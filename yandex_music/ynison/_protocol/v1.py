"""Адаптер первой версии протокола.

Пульт и плеер здесь пользуются одним способом: присылают изменённое состояние целиком.
"""

from dataclasses import replace
from typing import Dict, Optional, Tuple

import betterproto
from typing_extensions import override

from yandex_music.exceptions import YnisonUnsupportedError
from yandex_music.ynison import messages
from yandex_music.ynison._core.commands import Command
from yandex_music.ynison._core.commands.status import limit_status
from yandex_music.ynison._protocol.base import Payload, ProtocolAdapter
from yandex_music.ynison._protocol.device_snapshot import DeviceSnapshot
from yandex_music.ynison._protocol.interception import Interception
from yandex_music.ynison._protocol.json_object import is_object
from yandex_music.ynison._protocol.parse_error import make_parse_error
from yandex_music.ynison._protocol.playback_speed import decode_speed
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison._protocol.v1_queue import decode_queue, decode_version, encode_queue, encode_version
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import (
    Capability,
    DeviceType,
    PlaybackDevice,
    PlaybackState,
    PlaybackStatus,
    Queue,
    StateVersion,
)

_DISCONNECT_PAUSE_AUTHOR = 'server-paused-on-active-device-disconnecting'
_InterceptionType = ynison_state.PutYnisonStateRequestActivityInterceptionType
_INTERCEPTION_TYPES = {
    Interception.NONE: _InterceptionType.DO_NOT_INTERCEPT_BY_DEFAULT,
    Interception.IF_NO_ONE_ACTIVE: _InterceptionType.INTERCEPT_IF_NO_ONE_ACTIVE,
}


class V1Adapter(ProtocolAdapter):
    """Переводит публичную модель в сообщения :mod:`yandex_music.ynison.models.ynison_state`.

    Сервер присылает очередь целиком при каждом изменении статуса, поэтому разобранная очередь
    используется повторно, пока её содержимое в фреймах не меняется.
    """

    service = 'ynison_state.YnisonStateService/PutYnisonState'
    capabilities = frozenset(Capability) - {
        Capability.START_SOURCE,
        Capability.PRIVATE_GROUP,
        Capability.SPECTATOR,
    }
    forwards_commands = False
    has_shared_version = False

    def __init__(self) -> None:
        self._queue_data: Optional[Dict[str, object]] = None
        self._queue = Queue()

    @override
    def new_version(self, device_id: str, now_ms: int) -> StateVersion:
        return decode_version(messages.new_version(device_id, now_ms))

    @override
    def decode(self, data: Dict[str, object], now_ms: int) -> ServerUpdate:
        response = ynison_state.PutYnisonStateResponse()
        try:
            response = response.from_dict(data)

            return _decode_response(response, self._decode_queue(data, response), now_ms)
        except (AttributeError, KeyError, OverflowError, TypeError, ValueError) as e:
            failure = make_parse_error(type(response), e)

        raise failure

    def _decode_queue(self, data: Dict[str, object], response: ynison_state.PutYnisonStateResponse) -> Queue:
        message = response.player_state.player_queue
        queue_data = _get_object(_get_object(data, 'player_state', 'playerState'), 'player_queue', 'playerQueue')

        if len(queue_data) > 0 and queue_data == self._queue_data:
            return replace(self._queue, raw=message)

        self._queue = decode_queue(message)
        self._queue_data = queue_data

        return self._queue

    @override
    def encode_connect(self, device: DeviceSnapshot, state: Optional[PlaybackState], action_ms: int) -> Payload:
        profile = device.profile
        request = messages.build_full_state_request(device.id, title=profile.title, app_name=profile.app_name)
        request.player_action_timestamp_ms = action_ms

        full_state = request.update_full_state
        full_state.is_currently_active = device.is_active
        full_state.device.capabilities = ynison_state.DeviceCapabilities(
            can_be_player=profile.can_be_player,
            can_be_remote_controller=profile.can_be_remote_controller,
            volume_granularity=profile.volume_steps,
        )
        full_state.device.info.type = ynison_state.DeviceType(int(profile.type))
        full_state.device.info.app_version = profile.app_version
        full_state.device.volume = device.volume
        full_state.device.volume_info = _encode_volume(device.volume, device.volume_version)

        if state is not None:
            full_state.player_state = _encode_player_state(state)

        return request.to_dict()

    @override
    def encode_status(self, state: PlaybackState, action_ms: int) -> Payload:
        update = ynison_state.UpdatePlayingStatus(playing_status=_encode_status(state.status))

        return _encode_request(ynison_state.PutYnisonStateRequest(update_playing_status=update), action_ms)

    @override
    def encode_options(self, state: PlaybackState, action_ms: int) -> Payload:
        return self.encode_state(state, action_ms, Interception.NONE)

    @override
    def encode_state(self, state: PlaybackState, action_ms: int, interception: Interception) -> Payload:
        update = ynison_state.UpdatePlayerState(player_state=_encode_player_state(state))

        return _encode_request(ynison_state.PutYnisonStateRequest(update_player_state=update), action_ms, interception)

    @override
    def encode_command(self, command: Command, revision: str) -> Payload:
        raise YnisonUnsupportedError(f'Ynison v1 не пересылает команды: {type(command).__name__}')

    @override
    def encode_volume(self, device_id: str, volume: float, version: StateVersion, action_ms: int) -> Payload:
        update = ynison_state.UpdateVolumeInfo(device_id=device_id, volume_info=_encode_volume(volume, version))

        return _encode_request(ynison_state.PutYnisonStateRequest(update_volume_info=update), action_ms)

    @override
    def encode_active_device(self, device_id: Optional[str], action_ms: int) -> Payload:
        update = ynison_state.UpdateActiveDevice().from_dict({})
        update.device_id_optional = device_id

        return _encode_request(ynison_state.PutYnisonStateRequest(update_active_device=update), action_ms)

    @override
    def encode_session_params(self, mute_events_if_passive: bool, action_ms: int) -> Payload:
        update = ynison_state.UpdateSessionParams().from_dict({'muteEventsIfPassive': mute_events_if_passive})

        return _encode_request(ynison_state.PutYnisonStateRequest(update_session_params=update), action_ms)


def _get_object(data: Dict[str, object], *names: str) -> Dict[str, object]:
    return next((value for value in map(data.get, names) if is_object(value)), {})


def _decode_response(response: ynison_state.PutYnisonStateResponse, queue: Queue, now_ms: int) -> ServerUpdate:
    player_state = response.player_state
    has_player_state = betterproto.serialized_on_wire(player_state)
    has_status = betterproto.serialized_on_wire(player_state.status)
    has_queue = betterproto.serialized_on_wire(player_state.player_queue)
    devices = _decode_devices(response)
    active_device_id = response.active_device_id_optional

    return ServerUpdate(
        status=_decode_status(player_state.status, response.timestamp_ms, now_ms) if has_status else None,
        sent_position_ms=player_state.status.progress_ms if has_status else None,
        queue=queue if has_queue else None,
        devices=devices if len(devices) > 0 else None,
        has_active_device=has_player_state or len(devices) > 0,
        active_device_id=active_device_id if active_device_id != '' else None,
        is_disconnect_pause=player_state.status.version.device_id == _DISCONNECT_PAUSE_AUTHOR,
        rid=response.rid,
        message=response,
        player_message=player_state if has_player_state else None,
    )


def _decode_status(status: ynison_state.PlayingStatus, server_time_ms: int, now_ms: int) -> PlaybackStatus:
    version = decode_version(status.version)
    speed = decode_speed(status.playback_speed)
    is_dated = version.timestamp_ms > 0 and server_time_ms > version.timestamp_ms

    sent = PlaybackStatus(
        position_ms=status.progress_ms,
        duration_ms=status.duration_ms,
        paused=status.paused,
        speed=speed,
        timestamp_ms=version.timestamp_ms,
    )

    return PlaybackStatus(
        position_ms=sent.get_position_ms(server_time_ms) if is_dated else status.progress_ms,
        duration_ms=status.duration_ms,
        paused=status.paused,
        speed=speed,
        timestamp_ms=now_ms,
        version=version,
        raw=status,
    )


def _decode_devices(response: ynison_state.PutYnisonStateResponse) -> Tuple[PlaybackDevice, ...]:
    return tuple(_decode_device(device) for device in response.devices)


def _decode_device(device: ynison_state.Device) -> PlaybackDevice:
    has_volume_info = betterproto.serialized_on_wire(device.volume_info)

    return PlaybackDevice(
        id=device.info.device_id,
        title=device.info.title,
        type=DeviceType(int(device.info.type)),
        app_name=device.info.app_name,
        app_version=device.info.app_version,
        can_be_player=device.capabilities.can_be_player,
        can_be_remote_controller=device.capabilities.can_be_remote_controller,
        can_be_volume_controlled=device.capabilities.volume_granularity > 0,
        volume=device.volume_info.volume if has_volume_info else device.volume,
        is_offline=device.is_offline,
        volume_version=decode_version(device.volume_info.version),
    )


def _encode_status(status: PlaybackStatus) -> ynison_state.PlayingStatus:
    status = limit_status(status)
    base = status.raw if isinstance(status.raw, ynison_state.PlayingStatus) else ynison_state.PlayingStatus()

    return base.evolve(
        progress_ms=status.position_ms,
        duration_ms=status.duration_ms,
        paused=status.paused,
        playback_speed=status.speed,
        version=encode_version(status.version),
    )


def _encode_player_state(state: PlaybackState) -> ynison_state.PlayerState:
    base = state.raw if isinstance(state.raw, ynison_state.PlayerState) else ynison_state.PlayerState()
    queue = encode_queue(state.queue)
    changes: Dict[str, object] = {'status': _encode_status(state.status), 'player_queue': queue}

    if _get_current_id(base.player_queue) != _get_current_id(queue):
        changes['player_queue_inject_optional'] = ynison_state.PlayerQueueInject()

    return base.evolve(**changes)


def _get_current_id(queue: ynison_state.PlayerQueue) -> Optional[str]:
    index = queue.current_playable_index

    return queue.playable_list[index].playable_id if 0 <= index < len(queue.playable_list) else None


def _encode_volume(volume: float, version: StateVersion) -> ynison_state.DeviceVolume:
    message = ynison_state.DeviceVolume(volume=volume)

    if version.id != '':
        message.version = encode_version(version)

    return message


def _encode_request(
    request: ynison_state.PutYnisonStateRequest,
    action_ms: int,
    interception: Interception = Interception.NONE,
) -> Payload:
    request.rid = messages.generate_request_id()
    request.player_action_timestamp_ms = action_ms
    request.activity_interception_type = _INTERCEPTION_TYPES[interception]

    return request.to_dict()
