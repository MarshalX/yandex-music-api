"""Сессия Ynison без сети: управляемые часы и фреймы сервера первой версии протокола."""

import random
from typing import TYPE_CHECKING, Awaitable, Dict, List, Optional, Tuple

from typing_extensions import override

from yandex_music.ynison._core.calls import CallKind
from yandex_music.ynison._core.events import SessionEvents
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._core.session import PlayerSession
from yandex_music.ynison._protocol.interception import Interception
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import (
    DeviceProfile,
    PlaybackState,
    PlayerHandler,
    PlayerSettings,
    Queue,
    QueueItem,
)

from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, make_playing_status, make_queue, make_state

if TYPE_CHECKING:
    from yandex_music.exceptions import YnisonError

START_MS = 1_000_000


def make_rng(seed: int) -> random.Random:
    return random.Random(seed)  # noqa: S311


class RecordingHandler(PlayerHandler):
    """Плеер, который запоминает вызовы."""

    def __init__(self) -> None:
        self.calls: List[Tuple[object, ...]] = []

    @override
    def load(self, item: QueueItem, position_ms: int, paused: bool) -> Optional[Awaitable[None]]:
        self.calls.append(('load', item.id, position_ms, paused))

        return None

    @override
    def play(self) -> None:
        self.calls.append(('play',))

    @override
    def pause(self) -> None:
        self.calls.append(('pause',))

    @override
    def seek(self, position_ms: int) -> None:
        self.calls.append(('seek', position_ms))

    @override
    def stop(self) -> None:
        self.calls.append(('stop',))

    @override
    def set_volume(self, volume: float) -> None:
        self.calls.append(('volume', round(volume, 3)))

    @override
    def set_speed(self, speed: float) -> None:
        self.calls.append(('speed', speed))


class SessionHarness:
    """Плеер или пульт, чьи вызовы выполняются сразу, а запросы складываются в список."""

    def __init__(
        self,
        can_be_player: bool = True,
        settings: Optional[PlayerSettings] = None,
        has_queue_provider: bool = False,
    ) -> None:
        self.now_ms = START_MS
        self.handler = RecordingHandler()
        self.events = SessionEvents()
        self.errors: List[YnisonError] = []
        self.playbacks: List[PlaybackState] = []
        self.queues: List[Queue] = []
        self.sent: List[ynison_state.PutYnisonStateRequest] = []
        self.output = SessionOutput()
        self.auto_finish = True
        self.tick_ms = 0

        self.events.error.listeners.append(self.errors.append)
        self.events.playback.listeners.append(self.playbacks.append)
        self.events.queue.listeners.append(self.queues.append)

        self.adapter = V1Adapter()
        self.session = PlayerSession(
            self.adapter,
            CLIENT_DEVICE_ID,
            DeviceProfile('Test Player', can_be_player=can_be_player, volume=0.5),
            self.events,
            handler=self.handler if can_be_player else None,
            settings=settings,
            has_queue_provider=has_queue_provider,
            clock=self._tick,
            rng=make_rng(1),
        )
        _ = self.run(self.session.start())

    @property
    def calls(self) -> List[Tuple[object, ...]]:
        return self.handler.calls

    @property
    def last(self) -> ynison_state.PutYnisonStateRequest:
        return self.sent[-1]

    def connect(self) -> ynison_state.PutYnisonStateRequest:
        payloads = self.session.connect()
        self._record(payloads)

        return self.sent[-len(payloads)]

    def receive(self, response: ynison_state.PutYnisonStateResponse) -> SessionOutput:
        data: Dict[str, object] = dict(response.to_dict())

        return self.run(self.session.receive(self.adapter.decode(data, self.now_ms)))

    def run(self, output: SessionOutput) -> SessionOutput:
        self.output = output
        self._record(output.payloads)

        for call in output.calls:
            _ = call.invoke()
            if self.auto_finish or call.kind is not CallKind.LOAD:
                self.session.finish_call(call)

        return output

    def _tick(self) -> int:
        self.now_ms += self.tick_ms

        return self.now_ms

    def advance(self, delta_ms: int) -> None:
        self.now_ms += delta_ms

    def clear(self) -> None:
        self.handler.calls.clear()
        self.sent.clear()
        self.errors.clear()
        self.playbacks.clear()
        self.queues.clear()

    def become_active(self, size: int = 3, paused: bool = False, current: int = 0) -> None:
        """Подключается и забирает активность с заданной очередью."""
        _ = self.connect()
        status = make_playing_status(progress_ms=1000, paused=paused)
        _ = self.receive(own_state(queue=make_queue(size, current), status=status))
        self.clear()

    def echo(self) -> ynison_state.PutYnisonStateResponse:
        """Собирает ответ сервера на последний запрос с состоянием или статусом."""
        state = self.session.state
        request = self.last
        response = own_state()
        response.rid = request.rid
        data = request.to_dict()

        if 'updatePlayerState' in data:
            response.player_state = request.update_player_state.player_state
        elif 'updatePlayingStatus' in data:
            encoded = ynison_state.PutYnisonStateRequest().from_dict(
                dict(self.adapter.encode_state(state, 0, Interception.NONE))
            )
            response.player_state = encoded.update_player_state.player_state
            response.player_state.status = request.update_playing_status.playing_status
            response.player_state.status.version = ynison_state.UpdateVersion()

        return response

    def _record(self, payloads: List[Dict[str, object]]) -> None:
        self.sent.extend(ynison_state.PutYnisonStateRequest().from_dict(payload) for payload in payloads)


def own_state(
    queue: Optional[ynison_state.PlayerQueue] = None,
    status: Optional[ynison_state.PlayingStatus] = None,
    volume: float = 0.5,
) -> ynison_state.PutYnisonStateResponse:
    """Собирает состояние, в котором активно тестируемое устройство."""
    response = make_state(queue=queue, status=status)
    response.active_device_id_optional = CLIENT_DEVICE_ID
    response.devices.append(
        ynison_state.Device(
            info=ynison_state.DeviceInfo(device_id=CLIENT_DEVICE_ID, title='Test Player'),
            capabilities=ynison_state.DeviceCapabilities(can_be_player=True, volume_granularity=100),
            volume_info=ynison_state.DeviceVolume(volume=volume),
        )
    )

    return response


def foreign_version(version: int, timestamp_ms: int = START_MS) -> ynison_state.UpdateVersion:
    return ynison_state.UpdateVersion(device_id=PLAYER_DEVICE_ID, version=version, timestamp_ms=timestamp_ms)
