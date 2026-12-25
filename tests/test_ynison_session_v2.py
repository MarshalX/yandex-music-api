import json
import math
from typing import Callable, ClassVar, Dict, List, Optional, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonConflictError, YnisonError, YnisonServerError, YnisonUnsupportedError
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    MoveItemCommand,
    NextTrackCommand,
    PauseCommand,
    PlayCommand,
    PlayIndexCommand,
    PlayQueueCommand,
    RemoveItemsCommand,
    SeekCommand,
    SetRepeatCommand,
    SetShuffleCommand,
    SetSpeedCommand,
)
from yandex_music.ynison._core.events import SessionEvents
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._core.sent_actions import MAX_SENT_ACTIONS
from yandex_music.ynison._core.session import PlayerSession
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison._protocol.v2 import V2Adapter
from yandex_music.ynison._protocol.v2_commands import decode_command
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import (
    DeviceProfile,
    ItemType,
    PlaybackState,
    Queue,
    QueueItem,
    QueueType,
    RepeatMode,
    WaveSession,
)

from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, make_state
from .ynison_fake_server_v2 import SharedStateV2, make_v2_state
from .ynison_session_harness import RecordingHandler, make_rng

QUEUE = Queue.from_items((QueueItem(id='a'), QueueItem(id='b')), current_index=1)
TAKEOVER_TIMEOUT_MS = 10_000


class Harness:
    """Плеер на второй версии протокола без сети. Ответы сервера приходят только по требованию."""

    def __init__(self) -> None:
        self.now_ms = 1_000_000
        self.adapter = V2Adapter()
        self.handler = RecordingHandler()
        self.errors: List[YnisonError] = []
        self.playbacks: List[PlaybackState] = []
        self.sent: List[v2.PutYnisonStateRequest] = []
        self.responses: List[v2.PutYnisonStateResponse] = []
        self.shared = SharedStateV2(make_v2_state())
        self.shared.state.active_device_id = None

        events = SessionEvents()
        events.error.listeners.append(self.errors.append)
        events.playback.listeners.append(self.playbacks.append)
        self.session = PlayerSession(
            self.adapter,
            CLIENT_DEVICE_ID,
            DeviceProfile('Test Player', volume=0.5),
            events,
            handler=self.handler,
            clock=lambda: self.now_ms,
        )
        self.run(self.session.start())
        self.connect()

    def connect(self) -> None:
        self.run(SessionOutput(payloads=self.session.connect()))
        self.deliver()
        self.playbacks.clear()

    def run(self, output: SessionOutput) -> None:
        for call in output.calls:
            _ = call.invoke()
            self.session.finish_call(call)

        for payload in output.payloads:
            data: Dict[str, object] = json.loads(json.dumps(payload))
            request = v2.PutYnisonStateRequest.from_dict(data)
            self.sent.append(request)
            responses = [json.dumps(response.to_dict()) for response in self.shared.apply(request)]
            self.responses.extend(v2.PutYnisonStateResponse.from_dict(json.loads(item)) for item in responses)

    def receive(self, response: v2.PutYnisonStateResponse) -> None:
        data: Dict[str, object] = json.loads(json.dumps(response.to_dict()))
        self.run(self.session.receive(self.adapter.decode(data, self.now_ms)))

    def deliver(self) -> None:
        while len(self.responses) > 0:
            self.receive(self.responses.pop(0))

    def play_queue(self) -> None:
        self.run(self.session.execute(PlayQueueCommand(QUEUE)))

    @property
    def track_ids(self) -> Tuple[str, ...]:
        return tuple(item.id for item in self.session.state.queue.items)

    @property
    def commands(self) -> List[str]:
        return [type(request.command).__name__ for request in self.sent]


@pytest.fixture
def player() -> Harness:
    return Harness()


class TestTakeover:
    def test_queue_is_sent_after_activation(self, player: Harness) -> None:
        player.play_queue()

        assert player.commands == ['ConnectCommand', 'ActiveDeviceCommand']
        assert player.track_ids == ('1000', '1001', '1002')
        assert not player.session.is_active

        player.deliver()

        assert player.commands == ['ConnectCommand', 'ActiveDeviceCommand', 'PlayerStateCommand']
        assert player.session.is_active
        assert player.track_ids == ('a', 'b')
        assert player.shared.track_ids == ['a', 'b']
        assert player.handler.calls == [('load', 'b', 0, False)]
        assert player.playbacks[-1].queue.current_index == 1
        assert player.errors == []

    def test_reports_do_not_ask_for_activity(self, player: Harness) -> None:
        player.play_queue()
        player.deliver()

        interceptions = {request.activity_interception_type for request in player.sent}
        assert interceptions == {v2.ActivityInterceptionType.DO_NOT_INTERCEPT_BY_DEFAULT}

    def test_last_queue_wins(self, player: Harness) -> None:
        player.play_queue()
        player.run(player.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id='c'),)))))
        player.deliver()

        assert player.track_ids == ('c',)
        assert player.handler.calls == [('load', 'c', 0, False)]

    def test_other_device_becomes_active(self, player: Harness) -> None:
        player.play_queue()
        player.responses.clear()
        player.shared.state.active_device_id = PLAYER_DEVICE_ID
        player.receive(player.shared.make_active_device_update())
        assert player.errors == []

        player.receive(player.shared.make_active_device_update().evolve(rid=player.sent[-1].rid))

        assert len(player.errors) == 1
        assert isinstance(player.errors[0], YnisonConflictError)
        assert player.track_ids == ('1000', '1001', '1002')
        assert player.handler.calls == []

    def test_other_frames_do_not_cancel_it(self, player: Harness) -> None:
        player.play_queue()
        waiting = list(player.responses)
        player.responses.clear()
        devices = v2.DeviceStatesUpdate(devices=player.shared.state.devices)
        player.receive(v2.PutYnisonStateResponse(device_states_update=devices))
        assert player.errors == []

        player.responses.extend(waiting)
        player.deliver()
        assert player.track_ids == ('a', 'b')

    def test_late_activation_does_not_start_old_command(self, player: Harness) -> None:
        player.play_queue()
        player.responses.clear()
        player.now_ms += TAKEOVER_TIMEOUT_MS
        devices = v2.DeviceStatesUpdate(devices=player.shared.state.devices)
        player.receive(v2.PutYnisonStateResponse(device_states_update=devices))
        assert isinstance(player.errors[0], YnisonConflictError)

        player.receive(player.shared.make_active_device_update())
        assert player.track_ids == ('1000', '1001', '1002')
        assert player.handler.calls[0][:2] == ('load', '1000')

    def test_repeated_after_disconnect(self, player: Harness) -> None:
        player.play_queue()
        player.responses.clear()
        player.shared.state.active_device_id = None
        player.run(player.session.lose_connection())
        player.connect()

        assert player.session.is_active
        assert player.shared.track_ids == ['a', 'b']
        assert player.errors == []

    def test_error_cancels_it(self, player: Harness) -> None:
        player.play_queue()
        player.session.reject_edits()
        player.deliver()

        assert player.track_ids == ('1000', '1001', '1002')


class TestHandover:
    def test_state_before_handover_is_not_a_foreign_edit(self, player: Harness) -> None:
        stale = player.shared.make_active_device_update().to_dict()
        player.play_queue()
        player.deliver()
        player.handler.calls.clear()

        response = v2.PutYnisonStateResponse.from_dict(json.loads(json.dumps(stale)))
        assert response.active_device_update is not None
        assert response.active_device_update.full_state is not None
        response.active_device_update.full_state.active_device_id = CLIENT_DEVICE_ID
        player.receive(response)

        assert player.track_ids == ('a', 'b')
        assert player.handler.calls == []
        assert player.errors == []

    def test_activity_given_by_other_device(self, player: Harness) -> None:
        player.shared.state.active_device_id = CLIENT_DEVICE_ID
        player.receive(player.shared.make_active_device_update())

        assert player.handler.calls[0][:2] == ('load', '1000')

    def test_activity_is_returned_after_disconnect(self, player: Harness) -> None:
        player.play_queue()
        player.deliver()
        player.run(player.session.lose_connection())
        player.shared.state = make_v2_state()
        player.shared.state.active_device_id = None
        full_state = player.shared.state
        _ = player.session.connect()
        player.receive(v2.PutYnisonStateResponse(full_state=full_state))
        player.deliver()

        assert player.session.is_active
        assert player.shared.state.active_device_id == CLIENT_DEVICE_ID
        assert player.shared.track_ids == ['a', 'b']
        assert player.track_ids == ('a', 'b')
        assert player.errors == []


class TestReconnect:
    @pytest.mark.parametrize(
        ('position_ms', 'paused', 'action_ms'),
        [
            (100_000, False, 1_000_000),
            (90_000, False, 1_010_000),
            (150_000, False, 1_000_000),
            (40_000, True, 1_100_000),
        ],
        ids=['playing', 'buffered', 'started_from_middle', 'paused'],
    )
    def test_position_matches_action_time(
        self, player: Harness, position_ms: int, paused: bool, action_ms: int
    ) -> None:
        player.play_queue()
        player.deliver()
        player.now_ms += 100_000
        player.run(player.session.report_progress(position_ms, 300_000))
        if paused:
            player.run(player.session.execute(PauseCommand()))
        player.now_ms += 5_000
        player.run(player.session.lose_connection())
        player.run(SessionOutput(payloads=player.session.connect()))

        command = player.sent[-1].connect_command
        assert command is not None
        assert command.player_state_snapshot is not None
        assert command.player_state_snapshot.version is not None
        assert command.player_state_snapshot.version.action_timestamp_ms == action_ms

        full_state = v2.FullState(player_state=command.player_state_snapshot)
        data = json.loads(json.dumps(v2.PutYnisonStateResponse(full_state=full_state).to_dict()))
        update = player.adapter.decode(data, player.now_ms)
        assert update.status is not None
        assert update.status.position_ms == (position_ms if paused else position_ms + 5_000)

    @pytest.mark.parametrize('paused', [False, True])
    @pytest.mark.parametrize('case', ['noticed', 'unknown_revision', 'not_noticed'])
    def test_server_pause_does_not_stop_player(self, player: Harness, case: str, paused: bool) -> None:
        """Сервер ставит паузу с ревизией последнего отчёта плеера или с незнакомой."""
        player.play_queue()
        player.deliver()
        player.run(player.session.report_progress(20_000, 300_000))
        if paused:
            player.run(player.session.execute(PauseCommand()))
        calls = list(player.handler.calls)
        player.now_ms += 8_000
        player.run(player.session.lose_connection())
        if case != 'not_noticed':
            assert player.shared.disconnect(CLIENT_DEVICE_ID, player.now_ms)
            assert player.shared.status.paused
            assert player.shared.status.progress_ms == (20_000 if paused else 28_000)
        if case == 'unknown_revision':
            player.shared._touch()
        player.now_ms += 5_000
        player.sent.clear()
        player.connect()

        status = player.session.state.status
        expected_ms = 20_000 if paused else 33_000
        assert player.session.is_active
        assert player.track_ids == ('a', 'b')
        assert player.handler.calls == calls
        assert (status.paused, status.get_position_ms(player.now_ms)) == (paused, expected_ms)
        assert player.shared.state.active_device_id == CLIENT_DEVICE_ID
        assert case == 'unknown_revision' or player.errors == []
        reports = [item.player_state_command for item in player.sent if item.player_state_command is not None]
        if case == 'not_noticed' and not paused:
            assert len(reports) == 1
            assert reports[0].update_playing_status is not None
            assert reports[0].update_playing_status.progress_ms == 33_000
        elif case == 'not_noticed':
            assert reports == []

        data = json.loads(json.dumps(v2.PutYnisonStateResponse(full_state=player.shared.state).to_dict()))
        seen = player.adapter.decode(data, player.now_ms).status
        assert seen is not None
        assert (seen.paused, seen.position_ms) == (paused, expected_ms)


class TestReleaseAndPlay:
    """Сервер отвечает на запросы по одному, ответы приходят после следующих команд."""

    @pytest.fixture
    def active(self, player: Harness) -> Harness:
        player.play_queue()
        player.deliver()
        player.handler.calls.clear()

        return player

    def play(self, player: Harness, name: str) -> None:
        player.run(player.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id=name),)))))

    def get_loads(self, player: Harness) -> List[object]:
        return [call[1] for call in player.handler.calls if call[0] == 'load']

    def check_active(self, player: Harness, name: str) -> None:
        assert player.session.is_active
        assert not player.session.state.status.paused
        assert player.shared.state.active_device_id == CLIENT_DEVICE_ID
        assert player.shared.track_ids == [name]
        assert not player.shared.status.paused
        assert self.get_loads(player)[-1:] == [name]
        assert player.errors == []

    @pytest.mark.parametrize('answers_first', [False, True])
    def test_queue_is_played(self, active: Harness, answers_first: bool) -> None:
        active.run(active.session.release())
        if answers_first:
            active.deliver()
        self.play(active, 'x')
        active.deliver()

        self.check_active(active, 'x')

    def test_release_while_activity_is_reclaimed(self, active: Harness) -> None:
        active.run(active.session.lose_connection())
        assert active.shared.disconnect(CLIENT_DEVICE_ID, active.now_ms)
        active.run(SessionOutput(payloads=active.session.connect()))
        active.receive(active.responses.pop(0))
        active.run(active.session.release())
        self.play(active, 'x')
        active.deliver()

        self.check_active(active, 'x')

    def test_state_is_sent_once_after_reconnect(self, active: Harness) -> None:
        active.run(active.session.lose_connection())
        assert active.shared.disconnect(CLIENT_DEVICE_ID, active.now_ms)
        active.sent.clear()
        active.run(SessionOutput(payloads=active.session.connect()))
        active.deliver()

        assert active.commands == ['ConnectCommand', 'ActiveDeviceCommand', 'PlayerStateCommand']
        assert active.shared.state.active_device_id == CLIENT_DEVICE_ID
        assert not active.shared.status.paused

    @pytest.mark.parametrize('is_noticed', [False, True])
    def test_release_after_unanswered_start(self, player: Harness, is_noticed: bool) -> None:
        player.play_queue()
        player.responses.clear()
        player.run(player.session.lose_connection())
        if is_noticed:
            _ = player.shared.disconnect(CLIENT_DEVICE_ID, player.now_ms)
        player.run(player.session.release())
        player.connect()

        assert not player.session.is_active
        assert player.shared.state.active_device_id is None
        assert player.shared.status.paused
        assert self.get_loads(player) == []
        assert player.errors == []

    def test_last_queue_is_played(self, active: Harness) -> None:
        for name in ('x', 'y'):
            active.run(active.session.release())
            self.play(active, name)
        active.deliver()

        self.check_active(active, 'y')

    @pytest.mark.parametrize('answer_count', [0, 1])
    def test_last_release_wins(self, active: Harness, answer_count: int) -> None:
        active.run(active.session.release())
        self.play(active, 'x')
        for _index in range(answer_count):
            active.receive(active.responses.pop(0))
        active.run(active.session.release())
        active.deliver()

        assert not active.session.is_active
        assert active.shared.state.active_device_id is None
        assert active.handler.calls[-1] == ('stop',)

    def test_other_device_takes_activity(self, active: Harness) -> None:
        active.run(active.session.release())
        self.play(active, 'x')
        _ = active.responses.pop()
        active.shared.state.active_device_id = PLAYER_DEVICE_ID
        active.shared._touch()
        active.responses.append(active.shared.make_active_device_update())
        active.deliver()

        assert not active.session.is_active
        assert active.session.state.active_device_id == PLAYER_DEVICE_ID
        assert active.handler.calls[-1] == ('stop',)
        assert active.errors == []

    def test_transfer_after_release(self, active: Harness) -> None:
        active.run(active.session.release())
        active.deliver()
        active.shared.state.active_device_id = CLIENT_DEVICE_ID
        active.receive(active.shared.make_active_device_update())

        assert active.session.is_active


class TestVolume:
    def test_volume_is_applied_without_confirmation(self, player: Harness) -> None:
        player.run(player.session.set_volume(0.3, PLAYER_DEVICE_ID))
        player.run(player.session.set_volume(0.7, CLIENT_DEVICE_ID))

        assert player.responses == []
        volumes = {device.id: device.volume for device in player.session.state.devices}
        assert volumes[PLAYER_DEVICE_ID] == pytest.approx(0.3)
        assert volumes[CLIENT_DEVICE_ID] == pytest.approx(0.7)


class TestUnknownQueue:
    @pytest.fixture
    def active(self, player: Harness) -> Harness:
        player.shared.player_state.queue = v2.PlayerQueue.from_dict({'podcast_queue': {'id': 'fake'}})
        player.shared._touch()
        player.connect()
        player.run(player.session.activate())
        player.deliver()
        player.sent.clear()

        assert player.session.is_active
        assert player.session.state.queue.type is QueueType.UNKNOWN
        return player

    @pytest.mark.parametrize(
        'command',
        [
            AddTracksCommand((QueueItem(id='a'),)),
            PauseCommand(),
            PlayCommand(),
            NextTrackCommand(),
            SetShuffleCommand(enabled=True),
            SetRepeatCommand(RepeatMode.ALL),
        ],
        ids=repr,
    )
    def test_command_changes_nothing(self, active: Harness, command: Command) -> None:
        with pytest.raises(YnisonUnsupportedError):
            active.run(active.session.execute(command))

        assert active.sent == []

    def test_new_queue_replaces_it(self, active: Harness) -> None:
        active.play_queue()

        assert active.shared.track_ids == ['a', 'b']
        assert active.errors == []


def test_track_info_is_shown_to_remotes(player: Harness) -> None:
    player.play_queue()
    player.deliver()
    item = player.session.state.current_item
    assert item is not None
    player.run(player.session.report_track_info(item, 'Fake', 'fake/cover'))
    player.deliver()

    meta = player.shared.player_state.fallback_meta
    assert meta is not None
    assert (meta.title, meta.cover_url) == ('Fake', 'fake/cover')
    assert player.errors == []


class TestTrackInfo:
    def test_reported_title_reaches_remotes(self, player: Harness) -> None:
        player.play_queue()
        player.deliver()
        item = player.session.state.current_item
        assert item is not None
        assert player.shared.player_state.fallback_meta == v2.FallbackPlayableMeta()
        player.handler.calls.clear()
        player.run(player.session.report_track_info(item, 'Fake Title', 'fake-cover'))

        assert player.shared.player_state.fallback_meta == v2.FallbackPlayableMeta('Fake Title', 'fake-cover')
        assert player.handler.calls == []

    def test_late_title_is_ignored(self, player: Harness) -> None:
        player.play_queue()
        player.deliver()
        player.sent.clear()
        player.run(player.session.report_track_info(QUEUE.items[0], 'Fake Title', None))

        assert player.sent == []


class TestUnconfirmedCommands:
    @pytest.fixture
    def remote(self, player: Harness) -> Harness:
        player.shared.state.active_device_id = PLAYER_DEVICE_ID
        player.connect()
        player.sent.clear()

        return player

    @staticmethod
    def get_queues(sent: List[ynison_state.PutYnisonStateRequest]) -> List[List[str]]:
        queues = [item.update_player_state.player_state.player_queue.playable_list for item in sent]

        return [[playable.playable_id for playable in queue] for queue in queues if len(queue) > 0]

    def fall_back(
        self, remote: Harness, rejected_rid: str, active_device_id: Optional[str] = None
    ) -> List[ynison_state.PutYnisonStateRequest]:
        _ = remote.session.lose_connection()
        remote.session.replace_adapter(V1Adapter(), rejected_rid)
        _ = remote.session.connect()
        state = make_state()
        if active_device_id is not None:
            state.active_device_id_optional = active_device_id
        response: Dict[str, object] = dict(state.to_dict())
        output = remote.session.receive(V1Adapter().decode(response, remote.now_ms))
        for call in output.calls:
            _ = call.invoke()

        return [ynison_state.PutYnisonStateRequest().from_dict(payload) for payload in output.payloads]

    @pytest.mark.parametrize('rejected_rid', ['', 'foreign'])
    def test_unknown_result_is_reported(self, remote: Harness, rejected_rid: str) -> None:
        remote.run(remote.session.execute(PauseCommand()))
        remote.deliver()
        remote.run(remote.session.execute(SeekCommand(42_000)))
        remote.run(remote.session.execute(NextTrackCommand()))

        assert self.fall_back(remote, rejected_rid) == []
        assert len(remote.errors) == 2

    def test_long_series_is_repeated(self, remote: Harness) -> None:
        for index in range(40):
            remote.run(remote.session.execute(SeekCommand(index)))

        sent = self.fall_back(remote, remote.sent[0].rid)

        assert [item.update_playing_status.playing_status.progress_ms for item in sent] == list(range(40))
        assert remote.errors == []

    @pytest.mark.parametrize('rejected_rid', ['', 'foreign', 'own'])
    def test_takeover_of_free_activity(self, player: Harness, rejected_rid: str) -> None:
        player.play_queue()
        rid = rejected_rid if rejected_rid != 'own' else player.sent[-1].rid
        sent = self.fall_back(player, rid, active_device_id='')

        assert self.get_queues(sent) == [['a', 'b']]
        assert player.errors == []

    @pytest.mark.parametrize('is_own_first', [True, False])
    def test_foreign_switch_is_not_lost(self, remote: Harness, is_own_first: bool) -> None:
        remote.run(remote.session.execute(NextTrackCommand()))
        remote.deliver()
        assert remote.session.state.queue.current_index == 1

        def switch_back() -> None:
            press = v2.PlayerCommand(prev=v2.PrevCommand(), expected_revision='fake')
            data = [json.dumps(response.to_dict()) for response in remote.shared._command(press)]
            remote.responses.extend(v2.PutYnisonStateResponse.from_dict(json.loads(item)) for item in data)

        if not is_own_first:
            switch_back()
        remote.run(remote.session.execute(NextTrackCommand()))
        if is_own_first:
            switch_back()

        assert len(remote.responses) == 2
        remote.receive(remote.responses.pop(0))
        assert remote.session.state.queue.current_index == (2 if is_own_first else 0)
        remote.receive(remote.responses.pop(0))

        assert remote.session.state.queue.current_index == 1
        assert remote.session.get_unanswered_count() == 0
        assert remote.errors == []

    def test_journal_is_limited(self, remote: Harness) -> None:
        for index in range(MAX_SENT_ACTIONS + 50):
            remote.run(remote.session.execute(SeekCommand(index)))

        assert remote.session.get_unanswered_count() == MAX_SENT_ACTIONS

        remote.deliver()
        assert remote.session.get_unanswered_count() == 0

    @pytest.mark.parametrize('rejects_directly', [True, False])
    def test_failed_takeover_is_not_started_later(self, player: Harness, rejects_directly: bool) -> None:
        player.play_queue()
        rid = player.sent[-1].rid
        if rejects_directly:
            player.session.reject_edits()
        else:
            player.now_ms += TAKEOVER_TIMEOUT_MS
            player.receive(v2.PutYnisonStateResponse(device_states_update=v2.DeviceStatesUpdate(devices=[])))
            assert len(player.errors) == 1
        player.errors.clear()

        sent = self.fall_back(player, rid, active_device_id='')

        assert self.get_queues(sent) == []
        assert player.errors == []

    def test_volume_sent_by_client_is_counted(self, remote: Harness) -> None:
        remote.session.remember_volume(0.3, PLAYER_DEVICE_ID, 'fake-rid')
        assert remote.session.get_unanswered_count() == 1

        remote.receive(v2.PutYnisonStateResponse(rid='fake-rid'))
        assert remote.session.get_unanswered_count() == 0

    def test_old_request_is_delivered(self, remote: Harness) -> None:
        remote.run(remote.session.set_volume(0.3, PLAYER_DEVICE_ID))
        remote.run(remote.session.execute(NextTrackCommand()))
        assert remote.session.get_unanswered_count() == 2

        remote.now_ms += 5000
        assert remote.session.get_unanswered_count() == 0
        assert self.fall_back(remote, '') == []
        assert remote.errors == []

    def test_active_player_loses_nothing(self, player: Harness) -> None:
        player.play_queue()
        player.deliver()
        player.run(player.session.execute(PauseCommand()))

        assert player.session.get_unanswered_count() == 0


class TestTakeoverBeforeFallback:
    @pytest.mark.parametrize('is_rid_known', [False, True])
    def test_unsent_command_is_not_repeated(self, player: Harness, is_rid_known: bool) -> None:
        output = player.session.set_volume(0.3, PLAYER_DEVICE_ID)
        assert player.session.abandon(output)
        assert player.session.get_unanswered_count() == 0
        rid = str(output.payloads[-1]['rid']) if is_rid_known else ''
        _ = player.session.lose_connection()
        player.session.replace_adapter(V1Adapter(), rid)
        _ = player.session.connect()
        repeated = player.session.receive(V1Adapter().decode(make_state(active=False).to_dict(), player.now_ms))

        assert repeated.payloads == []
        assert player.errors == []

    def test_later_command_is_rejected(self, player: Harness) -> None:
        command = PlayQueueCommand(QUEUE)
        player.run(player.session.execute(command))
        player.run(player.session.set_volume(0.3, PLAYER_DEVICE_ID))
        rid = player.sent[-1].rid
        player.sent.clear()
        _ = player.session.lose_connection()
        player.session.replace_adapter(V1Adapter(), rid)

        goal = player.session._goal
        assert goal is not None
        assert goal.command is command
        assert len(player.session._rejected_actions) == 1


@pytest.mark.parametrize('is_echo_first', [True, False])
def test_foreign_next_is_not_lost(player: Harness, is_echo_first: bool) -> None:
    items = tuple(QueueItem(id=str(index)) for index in range(5))
    player.run(player.session.execute(PlayQueueCommand(Queue.from_items(items))))
    player.deliver()
    player.run(player.session.execute(NextTrackCommand()))
    echoes = list(player.responses)
    player.responses.clear()
    press = v2.PutYnisonStateResponse(forwarded_player_command=v2.PlayerCommand(next=v2.NextCommand()))

    for response in (*echoes, press) if is_echo_first else (press, *echoes):
        player.receive(response)
    player.deliver()

    assert player.session.state.queue.current_index == 2
    assert player.handler.calls[-1][:2] == ('load', '2')
    assert player.errors == []


@pytest.mark.parametrize('count', [65, 300, 1000])
def test_late_answers_do_not_reload(player: Harness, count: int) -> None:
    player.play_queue()
    player.deliver()
    player.handler.calls.clear()
    for index in range(count):
        player.now_ms += 1
        player.run(player.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id=str(index)),)))))
        player.run(player.session.execute(SeekCommand(index)))
        player.responses.append(player.shared.make_active_device_update())
        player.responses[-1] = v2.PutYnisonStateResponse.from_dict(
            json.loads(json.dumps(player.responses[-1].to_dict()))
        )
    player.deliver()

    assert [call[1] for call in player.handler.calls if call[0] == 'load'] == [str(index) for index in range(count)]
    assert player.track_ids == (str(count - 1),)
    assert player.errors == []


class TestRejectedSnapshot:
    ERROR: ClassVar[YnisonServerError] = YnisonServerError('fake', grpc_code=3, http_code=400)

    @pytest.fixture
    def active(self, player: Harness) -> Harness:
        player.play_queue()
        player.deliver()
        _ = player.session.lose_connection()
        player.shared.state.active_device_id = None
        player.sent.clear()
        player.responses.clear()
        player.handler.calls.clear()

        return player

    def reject(self, player: Harness) -> None:
        _ = player.session.connect()
        player.session.reject_edits(self.ERROR)
        _ = player.session.lose_connection()

    def reconnect(self, player: Harness) -> v2.ConnectCommand:
        player.run(SessionOutput(payloads=player.session.connect()))
        player.deliver()
        command = player.sent[0].connect_command
        assert command is not None

        return command

    def is_empty(self, command: v2.ConnectCommand) -> bool:
        snapshot = command.player_state_snapshot
        assert command.device_snapshot is not None
        assert snapshot is not None
        assert snapshot.state is not None
        assert snapshot.state.queue is not None

        return not command.device_snapshot.is_currently_active and snapshot.state.queue.wave_queue is None

    def test_queue_is_restored_after_empty_snapshot(self, active: Harness) -> None:
        self.reject(active)

        assert self.is_empty(self.reconnect(active))
        assert active.commands == ['ConnectCommand', 'ActiveDeviceCommand', 'PlayerStateCommand']
        assert active.track_ids == ('a', 'b')
        assert active.shared.track_ids == ['a', 'b']
        assert active.session.is_active
        assert active.handler.calls == []
        assert active.errors == []

    def test_rejected_restore_is_not_repeated(self, active: Harness) -> None:
        self.reject(active)
        _ = self.reconnect(active)
        active.session.reject_edits(self.ERROR)
        _ = active.session.lose_connection()
        active.shared.state.active_device_id = None
        active.sent.clear()

        assert self.is_empty(self.reconnect(active))
        assert active.commands == ['ConnectCommand', 'ActiveDeviceCommand', 'PlayerStateCommand']
        command = active.sent[-1].player_state_command
        assert command is not None
        assert command.update_state is None
        assert command.update_playing_status is not None
        assert active.track_ids == ('a', 'b')
        assert active.session.is_active

    def test_rejected_status_is_not_repeated(self, active: Harness) -> None:
        self.reject(active)
        for _index in range(2):
            _ = self.reconnect(active)
            active.session.reject_edits(self.ERROR)
            _ = active.session.lose_connection()
            active.shared.state.active_device_id = None
            active.sent.clear()

        assert self.is_empty(self.reconnect(active))
        assert active.commands == ['ConnectCommand', 'ActiveDeviceCommand']
        assert active.session.is_active

    @pytest.mark.parametrize('count', [1, 2, 3])
    def test_offline_edit_is_sent_after_rejections(self, active: Harness, count: int) -> None:
        active.run(active.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id='x'),)))))
        for _index in range(count):
            self.reject(active)

        assert self.is_empty(self.reconnect(active))
        assert active.shared.track_ids == ['x']
        assert active.track_ids == ('x',)

    @pytest.mark.parametrize(('delay_ms', 'is_empty'), [(100, True), (6_000, False)])
    def test_late_rejection_is_not_counted(self, active: Harness, delay_ms: int, is_empty: bool) -> None:
        self.reject(active)
        _ = self.reconnect(active)
        active.now_ms += delay_ms
        active.session.reject_edits(self.ERROR)
        _ = active.session.lose_connection()
        active.sent.clear()

        assert self.is_empty(self.reconnect(active)) == is_empty

    def test_empty_snapshot_can_be_rejected_too(self, active: Harness) -> None:
        for _index in range(4):
            self.reject(active)

        assert self.is_empty(self.reconnect(active))
        assert active.track_ids == ('a', 'b')

    def test_other_device_took_activity(self, active: Harness) -> None:
        self.reject(active)
        active.shared.state.active_device_id = PLAYER_DEVICE_ID
        _ = self.reconnect(active)

        assert not active.session.is_active
        assert active.commands == ['ConnectCommand']
        assert [call[0] for call in active.handler.calls] == ['stop']

    def test_full_snapshot_returns_after_stable_connection(self, active: Harness) -> None:
        self.reject(active)
        _ = self.reconnect(active)
        _ = active.session.lose_connection()
        active.sent.clear()

        assert not self.is_empty(self.reconnect(active))

    @pytest.mark.parametrize('error', [YnisonServerError('fake', grpc_code=14), YnisonError('fake')])
    def test_other_errors_keep_snapshot(self, active: Harness, error: YnisonError) -> None:
        _ = active.session.connect()
        active.session.reject_edits(error)
        _ = active.session.lose_connection()

        assert not self.is_empty(self.reconnect(active))


def test_duration_comes_from_progress_report(player: Harness) -> None:
    player.play_queue()
    player.deliver()
    play = v2.PlayerCommand(prev=v2.PrevCommand())
    player.receive(v2.PutYnisonStateResponse(forwarded_player_command=play))
    player.deliver()
    assert player.session.state.status.duration_ms == 0
    player.sent.clear()

    player.run(player.session.report_progress(1500, 200_000))

    assert (player.shared.status.progress_ms, player.shared.status.duration_ms) == (1500, 200_000)
    assert player.commands == ['PlayerStateCommand']


class TestInvalidSpeed:
    @pytest.mark.parametrize('speed', [0.0, -1.0, math.nan, math.inf])
    def test_command_is_rejected(self, speed: float) -> None:
        with pytest.raises(ValueError, match='Скорость'):
            _ = SetSpeedCommand(speed)

    @pytest.mark.parametrize('speed', [0.0, -1.0, math.nan, math.inf])
    def test_forwarded_command_is_rejected(self, speed: float) -> None:
        with pytest.raises(YnisonUnsupportedError):
            _ = decode_command(v2.PlayerCommand(set_playback_speed=v2.SetPlaybackSpeedCommand(speed=speed)))

    @pytest.mark.parametrize('speed', [0.0, -1.0, math.nan, math.inf])
    def test_foreign_status_is_played_at_normal_speed(self, player: Harness, speed: float) -> None:
        state = make_state()
        state.player_state.status.playback_speed = speed
        response: Dict[str, object] = dict(state.to_dict())
        update = V1Adapter().decode(response, player.now_ms)
        assert update.status is not None
        assert update.status.speed == 1.0

    @pytest.mark.parametrize('speed', [0.0, -1.0])
    def test_foreign_status_v2(self, player: Harness, speed: float) -> None:
        status = player.shared.player_state.playing_status
        assert status is not None
        status.playback_speed = speed
        player.connect()

        assert player.session.state.status.speed == 1.0


class TestLongQueue:
    """Сервер и пульты видят окно длинной очереди, поэтому индексы в их командах относятся к окну."""

    IDS: ClassVar[List[str]] = [str(index) for index in range(210)]

    @pytest.fixture
    def long(self, player: Harness) -> Harness:
        queue = Queue.from_items(tuple(QueueItem(id=item) for item in self.IDS), current_index=150)
        player.run(player.session.execute(PlayQueueCommand(queue)))
        player.deliver()
        assert self.get_window(player) != self.IDS[: len(self.get_window(player))]
        return player

    def get_window(self, player: Harness) -> List[str]:
        return player.shared.track_ids

    def get_revision(self, player: Harness) -> str:
        assert player.shared.state.player_state is not None
        assert player.shared.state.player_state.version is not None
        return player.shared.state.player_state.version.revision

    def forward(self, player: Harness, command: Command, revision: Optional[str] = None) -> None:
        revision = revision if revision is not None else self.get_revision(player)
        payload = json.loads(json.dumps(player.adapter.encode_command(command, revision)))
        message = v2.PutYnisonStateRequest.from_dict(payload).player_command
        player.receive(v2.PutYnisonStateResponse(forwarded_player_command=message))
        player.deliver()

    def test_play_item(self, long: Harness) -> None:
        target = self.get_window(long)[80]
        self.forward(long, PlayIndexCommand(80))

        assert long.errors == []
        assert long.session.state.current_item == QueueItem(id=target)
        assert long.handler.calls[-1][:2] == ('load', target)
        assert long.track_ids == tuple(self.IDS)

    def test_play_item_after_window_moved(self, long: Harness) -> None:
        revision = self.get_revision(long)
        before = self.get_window(long)
        long.run(long.session.execute(PlayIndexCommand(5)))
        assert self.get_window(long) != before

        self.forward(long, PlayIndexCommand(80), revision)

        assert long.errors == []
        assert long.session.state.current_item == QueueItem(id=before[80])

    def test_command_for_forgotten_revision(self, long: Harness) -> None:
        revision = self.get_revision(long)
        for index in range(65):
            long.run(long.session.execute(SeekCommand(index + 1)))
        long.sent.clear()
        long.handler.calls.clear()

        self.forward(long, PlayIndexCommand(80), revision)

        assert [type(error) for error in long.errors] == [YnisonConflictError]
        assert long.commands == ['PlayerStateCommand']
        assert long.handler.calls == []
        assert long.session.state.current_item == QueueItem(id='150')
        assert long.track_ids == tuple(self.IDS)

    def test_remove(self, long: Harness) -> None:
        window = self.get_window(long)
        self.forward(long, RemoveItemsCommand((10, 80)))

        assert long.errors == []
        assert long.track_ids == tuple(item for item in self.IDS if item not in (window[10], window[80]))
        assert long.session.state.current_item == QueueItem(id='150')

    @pytest.mark.parametrize('index', [0, 80])
    def test_add(self, long: Harness, index: int) -> None:
        position = self.IDS.index(self.get_window(long)[index])
        self.forward(long, AddTracksCommand((QueueItem(id='new'),), index))

        assert long.errors == []
        assert long.track_ids == (*self.IDS[:position], 'new', *self.IDS[position:])
        assert long.session.state.current_item == QueueItem(id='150')

    @pytest.mark.parametrize(('from_index', 'to_index'), [(80, 10), (10, 80)])
    def test_move(self, long: Harness, from_index: int, to_index: int) -> None:
        window = self.get_window(long)
        expected = [item for item in self.IDS if item != window[from_index]]
        expected.insert(self.IDS.index(window[to_index]), window[from_index])
        self.forward(long, MoveItemCommand(from_index, to_index))

        assert long.errors == []
        assert long.track_ids == tuple(expected)
        assert long.session.state.current_item == QueueItem(id='150')


class TestUnknownDuration:
    @pytest.fixture
    def playing(self, player: Harness) -> Harness:
        player.play_queue()
        player.deliver()
        player.now_ms += 1_200
        return player

    def get_sent(self, player: Harness) -> Tuple[int, int, bool]:
        status = player.shared.status
        return status.progress_ms, status.duration_ms, status.paused

    def test_position_is_kept_locally(self, playing: Harness) -> None:
        playing.run(playing.session.execute(PauseCommand()))

        assert self.get_sent(playing) == (0, 0, True)
        assert playing.session.state.status.position_ms == 1_200

        playing.run(playing.session.report_progress(1_200, 90_000))

        assert self.get_sent(playing) == (1_200, 90_000, True)

    @pytest.mark.parametrize('paused', [True, False])
    def test_reconnect(self, playing: Harness, paused: bool) -> None:
        if paused:
            playing.run(playing.session.execute(PauseCommand()))
        playing.run(playing.session.lose_connection())
        playing.now_ms += 300
        playing.connect()

        position_ms = 1_200 if paused else 1_500
        assert playing.session.is_active
        assert playing.session.state.status.get_position_ms(playing.now_ms) == position_ms
        assert playing.handler.calls[0] == ('load', 'b', 0, False)
        assert [call[0] for call in playing.handler.calls[1:]] == ['pause'] * paused

        playing.run(playing.session.report_progress(position_ms, 90_000))

        assert self.get_sent(playing) == (position_ms, 90_000, paused)

    def test_seek(self, playing: Harness) -> None:
        playing.run(playing.session.execute(SeekCommand(30_000)))

        assert self.get_sent(playing) == (0, 0, False)
        assert playing.session.state.status.position_ms == 30_000
        assert playing.handler.calls[-1] == ('seek', 30_000)

        playing.run(playing.session.report_progress(30_000, 90_000))

        assert self.get_sent(playing) == (30_000, 90_000, False)


@pytest.mark.parametrize('seed', range(150))
def test_random_actions_never_produce_rejected_state(seed: int) -> None:
    rng = make_rng(seed)
    player = Harness()
    numbers = (-(10**6), -1, 0, 1, 999, 5_000, 90_000, 90_001, 10**9)

    def make_queue() -> Queue:
        items = tuple(
            QueueItem(id=str(index), batch_id='batch', duration_ms=rng.choice((0, 90_000)))
            for index in range(rng.randint(1, 5))
        )
        queue = Queue.from_items(
            items,
            current_index=rng.randrange(len(items)),
            wave=rng.choice((None, WaveSession('fake-session', ('fake:seed',), items[:2]))),
        )
        stream = Queue(QueueType.GENERATIVE, items=(QueueItem(id='s', type=ItemType.INFINITE),), current_index=0)
        return rng.choice((queue, queue, queue, stream))

    def make_command() -> Command:
        return rng.choice(
            (
                PlayCommand(),
                PauseCommand(),
                SeekCommand(rng.choice(numbers)),
                SetSpeedCommand(rng.choice((0.01, 0.5, 2.0, 100.0))),
                NextTrackCommand(),
                PlayIndexCommand(rng.randrange(5)),
                SetRepeatCommand(rng.choice(list(RepeatMode))),
                SetShuffleCommand(enabled=rng.random() < 0.5),
                AddTracksCommand((QueueItem(id='new'),), rng.choice((None, 0))),
                MoveItemCommand(rng.randrange(3), rng.randrange(3)),
                RemoveItemsCommand((rng.randrange(3),)),
                PlayQueueCommand(make_queue(), rng.choice(numbers)),
            )
        )

    def reconnect() -> SessionOutput:
        player.run(player.session.lose_connection())
        player.now_ms += rng.choice((0, 100, 100_000))
        return SessionOutput(payloads=player.session.connect())

    def act() -> SessionOutput:
        actions: List[Callable[[], SessionOutput]] = [
            lambda: player.session.execute(make_command()),
            lambda: player.session.execute(make_command()),
            lambda: player.session.report_progress(rng.choice(numbers), rng.choice(numbers)),
            lambda: player.session.report_paused(rng.random() < 0.5, rng.choice((None, *numbers))),
            player.session.report_finished,
            reconnect,
        ]
        return rng.choice(actions)()

    player.play_queue()
    player.deliver()
    for _ in range(60):
        player.now_ms += rng.choice((0, 10, 5_000, 200_000))
        try:
            player.run(act())
        except v2.YnisonMessageError:
            raise
        except YnisonError:
            pass
        player.deliver()

    assert player.session.is_active
    assert len(player.sent) > 10
