"""Вторая версия протокола для :class:`tests.ynison_fake_server.FakeYnisonServer`."""

import contextlib
import json
import math
import random
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from typing_extensions import override
from websockets.exceptions import ConnectionClosed
from websockets.sync.server import ServerConnection
from websockets.typing import Data

from yandex_music.ynison.messages import get_timestamp
from yandex_music.ynison.models import v2

from .ynison_fake_server import PLAYER_DEVICE_ID, ClientT, FakeYnisonServer

V2_PATH = '/ynison_state.v2.YnisonStateService/PutYnisonState'

UNSUPPORTED_PROTOCOL_FRAME = json.dumps(
    {
        'error': {
            'details': {'ynison-error-code': '400090005', 'ynison-backoff-millis': '0:1000:5000:30000'},
            'grpc_code': 9,
            'http_code': 400,
            'http_status': 'Bad Request',
            'message': 'fake: protocol is not supported',
        }
    }
)

V2Script = Callable[[ServerConnection, 'FakeYnisonServerV2'], None]


def make_fallback_frame(rid: str, **changes: str) -> str:
    """Собирает отказ сервера: активное устройство работает по первой версии протокола."""
    details = {
        'ynison-error-code': '400090004',
        'contract_code': 'CONTRACT_V1_FALLBACK_REQUIRED',
        'reason': 'ACTIVE_DEVICE_USES_V1',
        'command_applied': 'false',
        'rid': rid,
        **changes,
    }

    return json.dumps(
        {'error': {'details': details, 'grpc_code': 9, 'http_code': 400, 'message': 'fake: active device uses v1'}}
    )


class RejectedRequestError(Exception):
    """Сервер отклоняет запрос и закрывает соединение."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.frame = json.dumps(
            {
                'error': {
                    'details': {},
                    'grpc_code': 3,
                    'http_code': 400,
                    'http_status': 'Bad Request',
                    'message': message,
                }
            }
        )


def validate_request(request: v2.PutYnisonStateRequest) -> None:
    """Проверяет запрос.

    Отказ получают команда без `expected_revision`, позиция больше длительности, в том числе
    в `connect_command`, и другие неверные значения.

    Raises:
        RejectedRequestError: Если запрос неверный.
    """
    command = request.command

    if isinstance(command, v2.PlayerCommand) and command.expected_revision == '':
        raise _make_rejection('Invalid V2 player command', 'player_command.expected_revision')

    state: Optional[v2.PlayerState] = None
    if isinstance(command, v2.PlayerStateCommand):
        state = command.update_state
        _check_status(
            command.update_playing_status, 'Invalid V2 player state', 'player_state_command.update_playing_status'
        )
        if state is not None:
            path = 'player_state_command.update_state.playing_status'
            _check_status(state.playing_status, 'Invalid V2 player state', path)
    elif isinstance(command, v2.ConnectCommand) and command.player_state_snapshot is not None:
        state = command.player_state_snapshot.state
        if state is not None:
            path = 'connect.player_state_snapshot.state.playing_status'
            _check_status(state.playing_status, 'Invalid V2 Connect', path)

    if state is None:
        return

    check_state(state)


def check_state(state: v2.PlayerState) -> None:
    """Проверяет состояние целиком.

    Raises:
        RejectedRequestError: Если состояние нарушает описание протокола.
    """
    problems = find_state_problems(state)
    if len(problems) > 0:
        raise RejectedRequestError(f'fake: invalid player state: {", ".join(problems)}')


def is_valid_status(status: v2.PlayingStatus) -> bool:
    """Проверяет позицию и скорость. Отказ из-за скорости является предположением."""
    is_valid_speed = math.isfinite(status.playback_speed) and status.playback_speed > 0

    return 0 <= status.progress_ms <= status.duration_ms and is_valid_speed


def _check_status(status: Optional[v2.PlayingStatus], title: str, path: str) -> None:
    if status is not None and not is_valid_status(status):
        raise _make_rejection(title, path)


def _make_rejection(title: str, path: str) -> RejectedRequestError:
    return RejectedRequestError(f'{title}: [MappingIssue[code=TARGET_CONSTRAINT_VIOLATION, path={path}]]')


def find_state_problems(state: v2.PlayerState) -> List[str]:
    """Находит нарушения инвариантов состояния, описанных в протоколе."""
    queue = state.queue
    if queue is None:
        return ['queue']

    branches = [name for name in queue.to_dict() if name.endswith('_queue')]
    problems: List[str] = []
    size = 0

    if len(branches) != 1:
        problems.append('queue oneof')
    if queue.wave_queue is not None:
        size = len(queue.wave_queue.playable_list)
        problems.extend(_find_wave_problems(queue.wave_queue))
    elif queue.video_wave_queue is not None:
        clips = queue.video_wave_queue
        size = len(clips.playable_list)
        keys = [entry.key for entry in clips.video_clip_sources]
        problems.extend(_find_key_problems(keys, [item.video_clip_source_key for item in clips.playable_list]))
        if not 0 <= clips.current_playable_index < size:
            problems.append('current_playable_index')

    shuffle = state.options.shuffle if state.options is not None else None
    if shuffle is not None and sorted(shuffle.playable_indices) != list(range(size)):
        problems.append('shuffle')
    if queue.empty_queue is None and state.fallback_meta is None:
        problems.append('fallback_meta')

    return problems


def _find_wave_problems(queue: v2.WaveQueue) -> List[str]:
    size = len(queue.playable_list)
    current = queue.current_playable_index
    live = queue.live_playable_index
    used_keys = [item.track_source_key for item in queue.playable_list]
    problems: List[str] = []

    if not 0 <= current < size:
        problems.append('current_playable_index')
    if (queue.wave_entity is None and live != size) or (queue.wave_entity is not None and not current <= live < size):
        problems.append('live_playable_index')

    recommended = queue.wave_entity.next_recommended_playable if queue.wave_entity is not None else None
    if recommended is not None:
        used_keys.append(recommended.track_source_key)
        if recommended.batch_id is None:
            problems.append('next_recommended_playable.batch_id')

    return [*problems, *_find_key_problems([entry.key for entry in queue.track_sources], used_keys)]


def _find_key_problems(keys: Sequence[int], used_keys: Sequence[int]) -> List[str]:
    is_valid = len(keys) == len(set(keys)) and set(used_keys) <= set(keys)

    return [] if is_valid else ['source keys']


class FakeYnisonServerV2(FakeYnisonServer):
    """Фейковый Ynison, который различает версии протокола по пути.

    Соединения первой версии обслуживает :class:`tests.ynison_fake_server.FakeYnisonServer`.
    """

    def __init__(self, v2_script: V2Script) -> None:
        self.v2_script = v2_script
        self.v2_count = 0
        self.v2_requests: List[v2.PutYnisonStateRequest] = []
        super().__init__()

    @override
    def patch_client(self, client: ClientT) -> ClientT:
        client = super().patch_client(client)
        client._state_uri = lambda redirect: f'ws://{redirect.host}{V2_PATH if client._protocol.is_v2 else "/state"}'
        return client

    def wait_v2_request(self, name: str, timeout: float = 5.0) -> v2.PutYnisonStateRequest:
        """Ждёт запрос второй версии с заполненным полем `name`."""

        def find() -> Optional[v2.PutYnisonStateRequest]:
            return next((item for item in self.v2_requests if getattr(item, name) is not None), None)

        self.wait_for(lambda: find() is not None, timeout)
        request = find()
        assert request is not None
        return request

    def record_v2(self, message: Data) -> v2.PutYnisonStateRequest:
        request = v2.PutYnisonStateRequest.from_dict(json.loads(message))
        with self._cond:
            self.v2_requests.append(request)
            self._cond.notify_all()
        return request

    @override
    def _handler(self, ws: ServerConnection) -> None:
        request = ws.request
        assert request is not None
        if request.path != V2_PATH:
            super()._handler(ws)
            return

        with self._cond:
            self._connections.append(ws)
            self._state_connections.append(ws)
            self.v2_count += 1
            self._cond.notify_all()
        with contextlib.suppress(ConnectionClosed):
            self.v2_script(ws, self)


def make_v2_state(size: int = 3, paused: bool = False) -> v2.FullState:
    """Собирает состояние, в котором играет другое устройство."""
    queue = v2.WaveQueue(
        live_playable_index=size,
        playable_list=[v2.TrackPlayable(track=v2.Track(id=str(1000 + i)), track_source_key=1) for i in range(size)],
        track_sources=[v2.TrackSourceWithKey(key=1, track_source=v2.TrackSource(wave_source=v2.WaveSource()))],
    )
    state = v2.PlayerState(
        playing_status=v2.PlayingStatus(progress_ms=1000, duration_ms=200000, paused=paused, playback_speed=1.0),
        queue=v2.PlayerQueue(wave_queue=queue, analytics_context=v2.AnalyticsContext(from_='fake')),
        options=v2.PlayerOptions(),
        fallback_meta=v2.FallbackPlayableMeta(title='Track 0'),
    )
    device = v2.Device(
        info=v2.DeviceInfo(
            device_id=PLAYER_DEVICE_ID, title='Fake Player', type=v2.DeviceType.ANDROID, app_name='fake'
        ),
        capabilities=v2.DeviceCapabilities(can_be_player=True, can_be_volume_controlled=True),
        volume_info=v2.DeviceVolume(volume=0.5),
    )
    return v2.FullState(
        player_state=v2.PlayerStateSnapshot(state=state, version=v2.PlayerStateVersion(revision='fake-initial')),
        devices=[device],
        active_device_id=PLAYER_DEVICE_ID,
    )


class SharedStateV2:
    """Сервер с памятью: применяет запросы второй версии и рассылает обновления одному клиенту.

    Команды пульта выполняет вымышленное активное устройство :data:`PLAYER_DEVICE_ID`.
    Активному устройству его собственные отчёты не возвращаются. Отчёт пассивного устройства сервер
    не применяет и отвечает своим состоянием, даже если устройство просит перехватить активность:
    активным его делает только `active_device_command`. Ответ на запрос содержит его `rid`, а неверный запрос
    приводит к ошибке и закрытию соединения. Команду с устаревшей `expected_revision` сервер выполняет.

    При обрыве связи с активным устройством сервер снимает активность и ставит паузу на позиции в момент обрыва.
    Версия остаётся от последнего отчёта, а от версии из `connect_command` она отличается. Состояние
    из `connect_command` сервер принимает, только если ещё считает устройство активным, то есть не заметил обрыв:
    `notices_disconnect = False`. Позицию, которая пришла только в `connect_command`, при следующем обрыве
    он не досчитывает.

    С `renews_pause_revision = True` пауза получает новую `revision`.
    """

    notices_disconnect = True
    renews_pause_revision = False

    def __init__(self, state: v2.FullState) -> None:
        self.state = state
        self.client_id = ''
        self.rejected: Tuple[str, ...] = ()
        self._revision = 0
        self._connection: Optional[ServerConnection] = None
        self._is_snapshot = False

    @property
    def player_state(self) -> v2.PlayerState:
        assert self.state.player_state is not None
        assert self.state.player_state.state is not None
        return self.state.player_state.state

    @property
    def queue(self) -> v2.WaveQueue:
        assert self.player_state.queue is not None
        assert self.player_state.queue.wave_queue is not None
        return self.player_state.queue.wave_queue

    @property
    def options(self) -> v2.PlayerOptions:
        assert self.player_state.options is not None
        return self.player_state.options

    @property
    def status(self) -> v2.PlayingStatus:
        assert self.player_state.playing_status is not None
        return self.player_state.playing_status

    @property
    def track_ids(self) -> List[str]:
        return [item.track.id if item.track is not None else '' for item in self.queue.playable_list]

    def get_device(self, device_id: str) -> v2.Device:
        return next(item for item in self.state.devices if item.info is not None and item.info.device_id == device_id)

    def script(self, ws: ServerConnection, server: FakeYnisonServerV2) -> None:
        self._connection = ws
        try:
            self._serve(ws, server)
        finally:
            if self._connection is ws:
                self._connection = None
                _ = self.disconnect(self.client_id, get_timestamp())

    def disconnect(self, device_id: str, now_ms: int) -> bool:
        """Отмечает обрыв связи с устройством.

        Returns:
            :obj:`bool`: Заметил ли сервер обрыв активного устройства. Тогда другим устройствам нужно разослать
                новое состояние.
        """
        if not self.notices_disconnect or device_id == '' or self.state.active_device_id != device_id:
            return False

        assert self.state.player_state is not None
        assert self.state.player_state.version is not None
        status = self.status
        changed_ms = self.state.player_state.version.action_timestamp_ms
        position_ms = status.progress_ms
        if not status.paused and changed_ms > 0 and not self._is_snapshot:
            position_ms += int(max(0, now_ms - changed_ms) * status.playback_speed)

        if self.renews_pause_revision:
            self._touch()
            self.state.player_state.version.action_timestamp_ms = changed_ms

        paused = status.evolve(progress_ms=min(position_ms, status.duration_ms), paused=True)
        self.state.player_state.state = self.player_state.evolve(playing_status=paused)
        self.state.active_device_id = None

        return True

    def _serve(self, ws: ServerConnection, server: FakeYnisonServerV2) -> None:
        for message in ws:
            request = server.record_v2(message)
            rejected = [name for name in self.rejected if getattr(request, name) is not None]
            if len(rejected) > 0:
                ws.send(make_fallback_frame(request.rid))
                continue
            try:
                responses = self.apply(request)
            except RejectedRequestError as e:
                ws.send(e.frame)
                ws.close(1000, 'Bye')
                return
            for response in responses:
                ws.send(json.dumps(response.to_dict()))

    def apply(self, request: v2.PutYnisonStateRequest) -> List[v2.PutYnisonStateResponse]:
        """Применяет запрос и возвращает ответы.

        Raises:
            RejectedRequestError: Если запрос неверный.
        """
        validate_request(request)

        return [response.evolve(rid=request.rid) for response in self._apply(request)]

    def _apply(self, request: v2.PutYnisonStateRequest) -> List[v2.PutYnisonStateResponse]:
        command = request.command

        if isinstance(command, v2.ConnectCommand):
            return [self._connect(command)]
        if isinstance(command, v2.ActiveDeviceCommand):
            return self._set_active_device(command.device_id)
        if isinstance(command, v2.PlayerStateCommand):
            return self._report(command)
        if isinstance(command, v2.PlayerCommand):
            return self._command(command)
        if isinstance(command, v2.VolumeCommand):
            self.get_device(command.device_id).volume_info = command.volume_info
            return []

        return []

    def make_active_device_update(self) -> v2.PutYnisonStateResponse:
        return v2.PutYnisonStateResponse(active_device_update=v2.ActiveDeviceUpdate(full_state=self.state))

    def make_state_update(self) -> v2.PutYnisonStateResponse:
        assert self.state.player_state is not None
        command = v2.PlayerStateCommand(update_state=self.player_state, version=self.state.player_state.version)
        return v2.PutYnisonStateResponse(forwarded_player_state_command=command)

    def push(self, server: FakeYnisonServerV2, response: v2.PutYnisonStateResponse) -> None:
        server.push(json.dumps(response.to_dict()))

    def forward(self, server: FakeYnisonServerV2, command: v2.PlayerCommand) -> None:
        """Пересылает клиенту команду другого пульта."""
        self.push(server, v2.PutYnisonStateResponse(forwarded_player_command=command))

    def _connect(self, command: v2.ConnectCommand) -> v2.PutYnisonStateResponse:
        snapshot = command.device_snapshot
        assert snapshot is not None
        assert snapshot.info is not None
        self.client_id = snapshot.info.device_id
        device = v2.Device(info=snapshot.info, capabilities=snapshot.capabilities, volume_info=snapshot.volume_info)

        if snapshot.connection_type is v2.ConnectionType.PRIVATE_GROUP:
            self.state = v2.FullState(
                player_state=command.player_state_snapshot, devices=[device], active_device_id=self.client_id
            )
        elif snapshot.connection_type is v2.ConnectionType.STANDARD:
            others = [item for item in self.state.devices if item.info != snapshot.info]
            self.state.devices = [*others, device]

        if snapshot.is_currently_active and self.state.active_device_id == self.client_id:
            self._is_snapshot = True
            self.state.player_state = command.player_state_snapshot

        return v2.PutYnisonStateResponse(full_state=self.state)

    def _set_active_device(self, device_id: Optional[str]) -> List[v2.PutYnisonStateResponse]:
        if self.state.active_device_id == device_id:
            return []

        self.state.active_device_id = device_id
        return [self.make_active_device_update()]

    def _command(self, command: v2.PlayerCommand) -> List[v2.PutYnisonStateResponse]:
        if self.state.active_device_id is None:
            return []
        if self.state.active_device_id == self.client_id:
            return [v2.PutYnisonStateResponse(forwarded_player_command=command)]

        self._run(command)
        self._touch()
        return [self.make_state_update()]

    def _report(self, command: v2.PlayerStateCommand) -> List[v2.PutYnisonStateResponse]:
        if self.state.active_device_id != self.client_id:
            return [self.make_active_device_update()]

        changes: Dict[str, object] = {}
        if command.update_playing_status is not None:
            changes['playing_status'] = command.update_playing_status
        if command.update_options is not None:
            changes['options'] = command.update_options
        state = command.update_state if command.update_state is not None else self.player_state.evolve(**changes)
        check_state(state)
        self._is_snapshot = False
        self.state.player_state = v2.PlayerStateSnapshot(state=state, version=command.version)

        return []

    def _touch(self) -> None:
        self._revision += 1
        assert self.state.player_state is not None
        self.state.player_state.version = v2.PlayerStateVersion(revision=f'fake-{self._revision}')

    def _run(self, message: v2.PlayerCommand) -> None:
        command = message.command

        if isinstance(command, (v2.PlayCommand, v2.PauseCommand)):
            self.status.paused = isinstance(command, v2.PauseCommand)
        elif isinstance(command, v2.SeekCommand):
            self.status.progress_ms = command.position_ms
        elif isinstance(command, v2.SetPlaybackSpeedCommand):
            self.status.playback_speed = command.speed
        elif isinstance(command, v2.SetRepeatModeCommand):
            self.options.repeat_mode = command.repeat_mode
        elif isinstance(command, v2.SetShuffleModeCommand):
            is_enabled = command.shuffle_mode is v2.ShuffleMode.SHUFFLE_MODE_ON
            self.options.shuffle = self._make_shuffle() if is_enabled else None
        elif isinstance(command, v2.PerformPlaybackRequestCommand):
            self._start(command)
        else:
            self._edit(command)

    def _edit(self, command: object) -> None:
        queue = self.queue

        if isinstance(command, v2.NextCommand):
            self._select(queue.current_playable_index + 1)
        elif isinstance(command, v2.PrevCommand):
            self._select(queue.current_playable_index - 1)
        elif isinstance(command, v2.PlayItemCommand):
            self._select(command.index)
        elif isinstance(command, v2.AddTracksToQueueCommand):
            index = command.insert_index if command.insert_index is not None else len(queue.playable_list)
            added = [v2.TrackPlayable(track=track, track_source_key=1) for track in command.tracks]
            self._replace_tracks([*queue.playable_list[:index], *added, *queue.playable_list[index:]])
        elif isinstance(command, v2.MovePlayableInQueueCommand):
            tracks = list(queue.playable_list)
            tracks.insert(command.destination_index, tracks.pop(command.source_index))
            self._replace_tracks(tracks)
        elif isinstance(command, v2.RemovePlayableFromQueueCommand):
            removed = set(command.indices)
            self._replace_tracks([item for i, item in enumerate(queue.playable_list) if i not in removed])

    def _select(self, index: int) -> None:
        assert 0 <= index < len(self.queue.playable_list)
        self.queue.current_playable_index = index
        self.status.progress_ms = 0

    def _replace_tracks(self, tracks: Sequence[v2.TrackPlayable]) -> None:
        current = self.queue.playable_list[self.queue.current_playable_index]
        self.queue.playable_list = list(tracks)
        self.queue.live_playable_index = len(tracks)
        self.queue.current_playable_index = next((i for i, item in enumerate(tracks) if item is current), 0)
        self.options.shuffle = self._make_shuffle() if self.options.shuffle is not None else None

    def _make_shuffle(self) -> v2.Shuffle:
        order = list(range(len(self.queue.playable_list)))
        random.Random(1).shuffle(order)  # noqa: S311
        return v2.Shuffle(playable_indices=order)

    def _start(self, command: v2.PerformPlaybackRequestCommand) -> None:
        assert command.play_album is not None
        assert command.play_album.album is not None
        self._replace_tracks(
            [v2.TrackPlayable(track=v2.Track(id=f'{command.play_album.album.id}-0'), track_source_key=1)]
        )
        self._select(0)
