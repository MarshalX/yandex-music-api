import contextlib
from dataclasses import replace
from typing import Callable, List, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonConnectionClosedError, YnisonError
from yandex_music.ynison._core.calls import Call, CallKind
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    NextTrackCommand,
    PauseCommand,
    PlayCommand,
    PlayQueueCommand,
    SeekCommand,
    SetRepeatCommand,
    SetSpeedCommand,
)
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._core.window import WINDOW_SIZE
from yandex_music.ynison._protocol.v1_queue import encode_queue
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import Queue, QueueItem, RepeatMode, StateVersion, WaveSession

from .ynison_fake_server import (
    CLIENT_DEVICE_ID,
    PLAYER_DEVICE_ID,
    SharedState,
    make_playing_status,
    make_queue,
    make_rejection,
    make_state,
)
from .ynison_session_harness import START_MS, SessionHarness, foreign_version, make_rng, own_state


def make_items(size: int) -> List[QueueItem]:
    return [QueueItem(id=str(index)) for index in range(size)]


def make_volume(volume: float, version: ynison_state.UpdateVersion) -> ynison_state.PutYnisonStateResponse:
    response = own_state(volume=volume)
    response.devices[-1].volume_info.version = version

    return response


def get_sent_size(harness: SessionHarness) -> int:
    return len(harness.last.update_player_state.player_state.player_queue.playable_list)


@pytest.fixture
def harness() -> SessionHarness:
    return SessionHarness()


@pytest.fixture
def active(harness: SessionHarness) -> SessionHarness:
    harness.become_active()

    return harness


@pytest.fixture
def remote() -> SessionHarness:
    harness = SessionHarness(can_be_player=False)
    _ = harness.connect()
    _ = harness.receive(make_state())
    harness.clear()

    return harness


class TestVolumeVersions:
    def test_stale_frame_does_not_revert_volume(self, active: SessionHarness) -> None:
        _ = active.receive(make_volume(0.3, foreign_version(5)))
        active.clear()
        _ = active.run(active.session.report_volume(0.7))
        own = active.last.update_volume_info.volume_info.version
        _ = active.receive(make_volume(0.3, foreign_version(5)))
        _ = active.receive(make_volume(0.7, own))

        assert active.calls == []
        assert active.session.volume == 0.7

    def test_confirmation_after_foreign_change_wins(self, active: SessionHarness) -> None:
        _ = active.run(active.session.report_volume(0.7))
        own = active.last.update_volume_info.volume_info.version
        _ = active.receive(make_volume(0.3, foreign_version(5)))
        _ = active.receive(make_volume(0.7, own))

        assert active.calls == [('volume', 0.3), ('volume', 0.7)]
        assert active.session.volume == pytest.approx(0.7)


class TestSpeedOfLoadedTrack:
    def test_new_queue_resets_speed(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(SetSpeedCommand(1.5)))
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items(make_items(2)))))

        assert active.calls == [('speed', 1.5), ('load', '0', 0, False), ('speed', 1.0)]

    def test_activation(self, harness: SessionHarness) -> None:
        _ = harness.connect()
        _ = harness.receive(own_state(status=make_playing_status(paused=False, playback_speed=1.5)))

        assert harness.calls[-1] == ('speed', 1.5)

    def test_foreign_track_change(self, active: SessionHarness) -> None:
        queue = make_queue(3, 2)
        queue.version = foreign_version(9)
        status = make_playing_status(progress_ms=0, paused=False, playback_speed=2.0)
        status.version = foreign_version(9)
        _ = active.receive(own_state(queue=queue, status=status))

        assert active.calls == [('load', '1002', 0, False), ('speed', 2.0)]


class TestSentWindow:
    def test_remote_and_takeover_send_window(self, remote: SessionHarness) -> None:
        command = PlayQueueCommand(Queue.from_items(make_items(1000)))
        _ = remote.run(remote.session.execute(command))
        idle = SessionHarness()
        _ = idle.connect()
        _ = idle.receive(make_state(active=False))
        _ = idle.run(idle.session.execute(command))

        assert get_sent_size(remote) == WINDOW_SIZE
        assert get_sent_size(idle) == WINDOW_SIZE
        assert len(idle.session.state.queue.items) == 1000

    def test_edit_after_lost_activity(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items(make_items(1000)))))
        response = active.echo()
        _ = active.receive(response)
        response.active_device_id_optional = PLAYER_DEVICE_ID
        _ = active.receive(response)
        _ = active.run(active.session.execute(SetRepeatCommand(RepeatMode.ALL)))

        assert get_sent_size(active) == WINDOW_SIZE

    def test_wave_preview_is_inside_window(self, active: SessionHarness) -> None:
        wave = WaveSession('fake-session', recommended=(QueueItem(id='next'),))
        queue = Queue.from_items(make_items(300), current_index=299, wave=wave)
        _ = active.run(active.session.execute(PlayQueueCommand(queue)))

        assert get_sent_size(active) == WINDOW_SIZE


class TestForeignClock:
    @pytest.mark.parametrize('skew_ms', [-30_000, 0, 30_000])
    def test_seek_is_exact(self, active: SessionHarness, skew_ms: int) -> None:
        status = make_playing_status(progress_ms=10_000, paused=False)
        status.version = foreign_version(8, timestamp_ms=START_MS + skew_ms)
        response = own_state(status=status)
        response.timestamp_ms = START_MS
        _ = active.receive(response)

        assert active.calls == [('seek', 10_000)]


class TestReleaseAfterReconnect:
    def test_release_while_activity_is_reclaimed(self, active: SessionHarness) -> None:
        _ = active.run(active.session.lose_connection())
        _ = active.connect()
        _ = active.receive(make_state(active=False))
        _ = active.run(active.session.release())
        _ = active.receive(make_state(active=False))

        assert not active.session.is_active
        assert active.calls[-1] == ('stop',)

    @pytest.mark.parametrize('has_status_answer', [False, True])
    def test_play_queue_before_answer(self, active: SessionHarness, has_status_answer: bool) -> None:
        paused = make_playing_status(1000, paused=True)
        _ = active.run(active.session.release())
        if has_status_answer:
            _ = active.receive(own_state(status=paused))
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id='x'),)))))
        sent = active.last
        _ = active.receive(own_state(status=paused))
        _ = active.receive(make_state(active=False, status=paused))
        sent_state = sent.update_player_state.player_state
        _ = active.receive(own_state(queue=sent_state.player_queue, status=sent_state.status))

        assert active.session.is_active
        assert not active.session.state.status.paused
        assert [call[:2] for call in active.calls if call[0] == 'load'] == [('load', 'x')]
        assert active.calls[-1][0] == 'load'
        assert active.errors == []

    def test_other_device_takes_activity_after_release(self, active: SessionHarness) -> None:
        _ = active.run(active.session.release())
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id='x'),)))))
        _ = active.receive(make_state(active=False))
        state = make_state()
        state.player_state.player_queue.version = foreign_version(77)
        _ = active.receive(state)

        assert not active.session.is_active
        assert active.session.state.active_device_id == PLAYER_DEVICE_ID
        assert active.calls[-1] == ('stop',)

    def test_release_without_connection(self, active: SessionHarness) -> None:
        _ = active.run(active.session.lose_connection())
        _ = active.run(active.session.release())
        active.clear()
        _ = active.connect()
        _ = active.receive(own_state())

        assert not active.session.is_active
        assert active.calls == []
        assert active.last.to_dict()['updateActiveDevice'] == {}
        assert active.session.state.active_device_id is None


class TestMirroredCommands:
    def test_own_requests_are_not_conflicts(self, remote: SessionHarness) -> None:
        version = StateVersion(id='777', device_id=CLIENT_DEVICE_ID, timestamp_ms=START_MS)
        _ = remote.run(remote.session.mirror(NextTrackCommand(), version, version))
        assert remote.session.has_pending_edits()

        queue = make_queue(3, 1)
        queue.version = ynison_state.UpdateVersion(device_id=CLIENT_DEVICE_ID, version=777, timestamp_ms=START_MS)
        _ = remote.run(remote.session.execute(AddTracksCommand((QueueItem(id='new'),))))
        remote.queues.clear()
        _ = remote.receive(make_state(queue=queue))

        assert remote.errors == []
        assert remote.queues == []
        assert len(remote.session.state.queue.items) == 4

    def test_command_without_connection_is_not_lost_silently(self, remote: SessionHarness) -> None:
        before = remote.session.state
        _ = remote.run(remote.session.lose_connection())

        with pytest.raises(YnisonConnectionClosedError):
            _ = remote.session.execute(AddTracksCommand((QueueItem(id='new'),)))
        assert remote.session.state == before


class TestRecommendations:
    def test_kept_without_session(self, remote: SessionHarness) -> None:
        queue = make_queue(2)
        queue.version = foreign_version(9)
        queue.queue = ynison_state.PlayerQueueQueue(
            wave_queue=ynison_state.PlayerQueueQueueWaveQueue(
                recommended_playable_list=[ynison_state.Playable(playable_id='next')]
            )
        )
        _ = remote.receive(make_state(queue=queue))
        _ = remote.run(remote.session.execute(SetRepeatCommand(RepeatMode.ALL)))
        sent = remote.last.update_player_state.player_state.player_queue.queue.wave_queue

        assert [item.playable_id for item in sent.recommended_playable_list] == ['next']

    @pytest.fixture
    def waiting(self) -> SessionHarness:
        harness = SessionHarness(has_queue_provider=True)
        harness.become_active()
        queue = Queue.from_items(make_items(1), wave=WaveSession('fake-session'))
        _ = harness.run(harness.session.execute(PlayQueueCommand(queue)))
        _ = harness.run(harness.session.report_finished())
        harness.clear()

        return harness

    def test_queue_edited_while_waiting(self, waiting: SessionHarness) -> None:
        requested = waiting.session.state.queue
        _ = waiting.run(waiting.session.execute(AddTracksCommand((QueueItem(id='added'),))))
        _ = waiting.run(waiting.session.extend_queue(requested, [QueueItem(id='late')]))

        assert waiting.calls == [('load', 'added', 0, False)]

    def test_late_answer_does_not_cancel_new_request(self, waiting: SessionHarness) -> None:
        obsolete = replace(waiting.session.state.queue, generation=-1)
        _ = waiting.run(waiting.session.extend_queue(obsolete, []))
        _ = waiting.run(waiting.session.extend_queue(waiting.session.state.queue, [QueueItem(id='next')]))

        assert waiting.calls == [('load', 'next', 0, False)]


class TestHandlerErrors:
    def test_failed_control_is_reported(self, active: SessionHarness) -> None:
        reason = ValueError('fake')
        _ = active.run(active.session.fail_call(Call(CallKind.PAUSE, lambda: None), reason))

        assert len(active.errors) == 1
        assert isinstance(active.errors[0], YnisonError)
        assert active.errors[0].__cause__ is reason
        assert active.calls == []


class TestAfterEndOfQueue:
    def test_play_restarts_finished_track(self, harness: SessionHarness) -> None:
        harness.become_active(size=1)
        _ = harness.run(harness.session.report_finished())
        _ = harness.run(harness.session.execute(AddTracksCommand((QueueItem(id='new'),))))
        harness.clear()
        _ = harness.run(harness.session.execute(PlayCommand()))

        assert harness.session.state.queue.current_index == 0
        assert not harness.session.state.status.paused

    def test_paused_on_device(self, active: SessionHarness) -> None:
        _ = active.run(active.session.report_paused(True, 7000))

        assert active.calls == []
        assert active.last.update_playing_status.playing_status.paused
        assert active.last.update_playing_status.playing_status.progress_ms == 7000

        _ = active.run(active.session.execute(PauseCommand()))
        assert active.calls == []


class TestTrackInfo:
    def test_missing_title_is_sent(self, active: SessionHarness) -> None:
        item = QueueItem(id='1')
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items((item, QueueItem(id='2'))))))
        active.clear()

        _ = active.run(active.session.report_track_info(item, 'Fake', 'fake/cover'))

        playables = active.last.update_player_state.player_state.player_queue.playable_list
        assert [(playable.title, playable.cover_url_optional) for playable in playables] == [
            ('Fake', 'fake/cover'),
            ('', None),
        ]
        assert active.calls == []

    def test_known_title_is_kept(self, active: SessionHarness) -> None:
        item = QueueItem(id='1', title='Known', cover_url='known/cover')
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items((item,)))))
        active.clear()

        _ = active.run(active.session.report_track_info(item, 'Fake', 'fake/cover'))

        assert active.sent == []

    def test_late_info_of_previous_track(self, active: SessionHarness) -> None:
        item = QueueItem(id='1')
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items((item, QueueItem(id='2'))))))
        _ = active.run(active.session.execute(NextTrackCommand()))
        active.clear()

        _ = active.run(active.session.report_track_info(item, 'Fake', None))

        assert active.sent == []

    def test_error_after_track_info_skips_track(self, active: SessionHarness) -> None:
        item = QueueItem(id='1')
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items((item, QueueItem(id='2'))))))
        _ = active.run(active.session.report_track_info(item, 'Fake', None))
        _ = active.run(active.session.report_error(item, ValueError('fake')))

        assert active.calls[-1] == ('load', '2', 0, False)


@pytest.mark.parametrize(
    ('count', 'keeps_status_version', 'clock_step_ms'),
    [(65, True, 1), (65, False, 1), (65, True, -1), (65, False, -1), (300, True, -1), (300, False, 1), (1000, True, 1)],
)
def test_late_answers_do_not_reload(
    active: SessionHarness, count: int, keeps_status_version: bool, clock_step_ms: int
) -> None:
    shared = SharedState(own_state())
    shared.keeps_status_version = keeps_status_version
    answers: List[ynison_state.PutYnisonStateResponse] = []
    active.handler.calls.clear()
    active.sent.clear()

    for index in range(count):
        active.now_ms += clock_step_ms
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id=str(index)),)))))
        _ = active.run(active.session.execute(SeekCommand(index + 1)))
    for request in active.sent:
        shared.apply(request)
        answers.append(ynison_state.PutYnisonStateResponse().from_json(shared.state.to_json()))
    active.sent.clear()
    for answer in answers:
        _ = active.receive(answer)

    assert [call[1] for call in active.handler.calls if call[0] == 'load'] == [str(index) for index in range(count)]
    assert [call[0] for call in active.handler.calls].count('seek') == count
    assert [item.id for item in active.session.state.queue.items] == [str(count - 1)]
    assert active.sent == []
    assert active.errors == []


class TestStatusLimits:
    """Сервер отвергает статус с позицией больше длительности."""

    @pytest.fixture
    def playing(self, active: SessionHarness) -> SessionHarness:
        queue = Queue.from_items((QueueItem(id='a'), QueueItem(id='b')))
        _ = active.run(active.session.execute(PlayQueueCommand(queue)))
        _ = active.receive(own_state(queue=self.get_state(active).player_queue, status=self.get_state(active).status))
        active.advance(2_011)
        active.clear()

        return active

    def get_state(self, harness: SessionHarness) -> ynison_state.PlayerState:
        return harness.last.update_player_state.player_state

    def get_status(self, harness: SessionHarness) -> Tuple[int, int]:
        status = harness.last.update_playing_status.playing_status

        return status.progress_ms, status.duration_ms

    def test_position_is_sent_with_duration(self, playing: SessionHarness) -> None:
        _ = playing.run(playing.session.execute(PauseCommand()))

        assert self.get_status(playing) == (0, 0)
        assert playing.session.state.status.position_ms == 2_011

        _ = playing.run(playing.session.report_progress(2_011, 90_000))

        assert self.get_status(playing) == (2_011, 90_000)

    @pytest.mark.parametrize('keeps_status_version', [True, False])
    def test_echo_does_not_rewind(self, playing: SessionHarness, keeps_status_version: bool) -> None:
        _ = playing.run(playing.session.execute(PauseCommand()))
        status = playing.last.update_playing_status.playing_status
        if not keeps_status_version:
            status = status.evolve(version=ynison_state.UpdateVersion())
        playing.clear()
        _ = playing.receive(own_state(queue=make_queue(2), status=status))

        assert playing.session.state.status.position_ms == 2_011
        assert not any(call[0] == 'seek' for call in playing.calls)

    def test_foreign_pause_does_not_rewind(self, playing: SessionHarness) -> None:
        shared = SharedState(own_state(queue=encode_queue(playing.session.state.queue)))
        shared.state.player_state.status = make_playing_status(0, 0, paused=True)
        shared.state.player_state.status.version = foreign_version(77)
        _ = playing.receive(shared.state)

        assert [call[0] for call in playing.calls] == ['pause']
        assert playing.session.state.status.position_ms == 2_011

    def test_mirrored_pause_is_confirmed(self, remote: SessionHarness) -> None:
        state = make_state()
        state.player_state.status = make_playing_status(0, 0, paused=False)
        state.player_state.status.version = foreign_version(77)
        _ = remote.receive(state)
        remote.advance(2_011)
        version = StateVersion(id='900', device_id=CLIENT_DEVICE_ID, timestamp_ms=START_MS + 2_011)
        _ = remote.run(remote.session.mirror(PauseCommand(), version))
        assert remote.session.has_pending_edits()

        state.player_state.status = make_playing_status(0, 0, paused=True)
        state.player_state.status.version = ynison_state.UpdateVersion()
        _ = remote.receive(state)

        assert not remote.session.has_pending_edits()
        assert remote.session.state.status.paused

    def test_connect(self, playing: SessionHarness) -> None:
        _ = playing.run(playing.session.lose_connection())
        request = playing.connect().update_full_state

        assert request.is_currently_active
        assert request.player_state.status.progress_ms == 0
        assert playing.session.state.status.position_ms == 2_011


@pytest.mark.parametrize('seed', range(100))
def test_random_actions_never_produce_rejected_state(active: SessionHarness, seed: int) -> None:
    rng = make_rng(seed)
    numbers = (-(10**6), -1, 0, 1, 999, 5_000, 90_000, 90_001, 10**9)
    shared = SharedState(own_state())
    handled = 0

    def make_command() -> Command:
        items = tuple(
            QueueItem(id=str(index), duration_ms=rng.choice((0, 90_000))) for index in range(rng.randint(1, 5))
        )
        return rng.choice(
            (
                PlayCommand(),
                PauseCommand(),
                SeekCommand(rng.choice(numbers)),
                SetSpeedCommand(rng.choice((0.01, 0.5, 2.0, 100.0))),
                NextTrackCommand(),
                SetRepeatCommand(rng.choice(list(RepeatMode))),
                AddTracksCommand((QueueItem(id='new'),), rng.choice((None, 0))),
                PlayQueueCommand(Queue.from_items(items), rng.choice(numbers)),
            )
        )

    def reconnect() -> SessionOutput:
        _ = active.run(active.session.lose_connection())
        active.advance(rng.choice((0, 100, 100_000)))
        _ = active.connect()

        return SessionOutput()

    actions: List[Callable[[], SessionOutput]] = [
        lambda: active.session.execute(make_command()),
        lambda: active.session.execute(make_command()),
        lambda: active.session.report_progress(rng.choice(numbers), rng.choice(numbers)),
        lambda: active.session.report_paused(rng.random() < 0.5, rng.choice((None, *numbers))),
        active.session.report_finished,
        reconnect,
    ]
    active.clear()

    for _index in range(60):
        active.advance(rng.choice((0, 10, 5_000, 200_000)))
        with contextlib.suppress(YnisonError):
            _ = active.run(rng.choice(actions)())
        while handled < len(active.sent):
            request = active.sent[handled]
            handled += 1
            assert make_rejection(request) is None
            shared.apply(request)
            _ = active.receive(ynison_state.PutYnisonStateResponse().from_json(shared.state.to_json()))

    assert active.session.is_active
    assert handled > 10


class TestForeignNext:
    """Сервер выполняет запросы по очереди: последний фрейм всегда верный.

    Плеер, правку которого опередило чужое переключение, принимает его и отправляет своё состояние заново.
    """

    @staticmethod
    def make_frame(state: ynison_state.PlayerState, active_id: str) -> ynison_state.PutYnisonStateResponse:
        response = own_state(queue=state.player_queue, status=state.status)
        response.active_device_id_optional = active_id

        return response

    @pytest.mark.parametrize('size', [5, 1000])
    @pytest.mark.parametrize('is_player', [True, False])
    @pytest.mark.parametrize('is_echo_first', [True, False])
    def test_last_frame_wins(
        self, active: SessionHarness, remote: SessionHarness, size: int, is_player: bool, is_echo_first: bool
    ) -> None:
        harness = active if is_player else remote
        active_id = CLIENT_DEVICE_ID if is_player else PLAYER_DEVICE_ID
        _ = harness.run(harness.session.execute(PlayQueueCommand(Queue.from_items(make_items(size)))))
        first = harness.last.update_player_state.player_state
        _ = harness.receive(self.make_frame(first, active_id))
        _ = harness.run(harness.session.execute(NextTrackCommand()))
        own = harness.last.update_player_state.player_state
        foreign = ynison_state.PlayerState(
            status=own.status,
            player_queue=own.player_queue.evolve(current_playable_index=3, version=foreign_version(77)),
        )

        for state in (own, foreign) if is_echo_first else (foreign, own):
            _ = harness.receive(self.make_frame(state, active_id))

        is_republished = is_player and not is_echo_first
        if is_republished:
            assert harness.last.update_player_state.player_state.player_queue.current_playable_index == 3
            _ = harness.receive(self.make_frame(harness.last.update_player_state.player_state, active_id))

        assert harness.session.state.queue.current_index == (3 if is_echo_first or is_republished else 1)
        assert len(harness.session.state.queue.items) == size
        assert not harness.session.has_pending_edits()

    def test_old_echo_does_not_return(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items(make_items(5)))))
        sent = [active.last.update_player_state.player_state.player_queue]
        for _index in range(2):
            _ = active.run(active.session.execute(NextTrackCommand()))
            sent.append(active.last.update_player_state.player_state.player_queue)

        for queue in sent:
            _ = active.receive(own_state(queue=queue))
            assert active.session.state.queue.current_index == 2


class TestRemoteWindow:
    @pytest.mark.parametrize(('is_edited', 'size', 'index'), [(True, 999, 500), (False, 1000, 501)])
    def test_foreign_change_keeps_full_queue(
        self, remote: SessionHarness, is_edited: bool, size: int, index: int
    ) -> None:
        _ = remote.run(remote.session.execute(PlayQueueCommand(Queue.from_items(make_items(1000), current_index=500))))
        window = remote.last.update_player_state.player_state.player_queue
        _ = remote.receive(own_state(queue=window))
        assert len(remote.session.state.queue.items) == 1000

        if is_edited:
            _ = window.playable_list.pop()
        else:
            window.current_playable_index += 1
        window.version = foreign_version(77)
        _ = remote.receive(own_state(queue=window))

        queue = remote.session.state.queue
        assert (len(queue.items), queue.current_index) == (size, index)
        assert queue.items[index].id == str(index)
        assert remote.errors == []
