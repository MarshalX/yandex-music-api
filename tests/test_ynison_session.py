from typing import List

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import (
    YnisonConflictError,
    YnisonError,
    YnisonNoActiveDeviceError,
    YnisonQueueBoundaryError,
    YnisonUnsupportedError,
)
from yandex_music.ynison._core.calls import Call
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    NextTrackCommand,
    PauseCommand,
    PlayCommand,
    PlayIndexCommand,
    PlayQueueCommand,
    PreviousTrackCommand,
    RemoveItemsCommand,
    SeekCommand,
    SetRepeatCommand,
    SetShuffleCommand,
    SetSpeedCommand,
    StartCommand,
)
from yandex_music.ynison._core.window import WINDOW_SIZE
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import (
    ConnectionState,
    PlaybackState,
    PlayerSettings,
    Queue,
    QueueItem,
    RepeatMode,
    Source,
    WaveSession,
)

from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, make_playing_status, make_queue, make_state
from .ynison_session_harness import SessionHarness, foreign_version, own_state


@pytest.fixture
def harness() -> SessionHarness:
    return SessionHarness()


@pytest.fixture
def active(harness: SessionHarness) -> SessionHarness:
    harness.become_active()
    return harness


@pytest.fixture
def remote() -> SessionHarness:
    result = SessionHarness(can_be_player=False)
    _ = result.connect()
    _ = result.receive(make_state(status=make_playing_status(paused=False)))
    result.clear()
    return result


def make_wave(*recommended: str) -> Queue:
    return Queue.from_items(
        (QueueItem(id='w0'),),
        source=Source.wave(['fake:seed']),
        wave=WaveSession('fake-session', recommended=tuple(QueueItem(id=item) for item in recommended)),
    )


class TestActivity:
    def test_activation_loads_current_item(self, harness: SessionHarness) -> None:
        _ = harness.connect()
        _ = harness.receive(make_state())
        assert not harness.session.is_active
        assert harness.calls == []

        queue = make_queue(3, 1)
        queue.version = foreign_version(2)
        status = make_playing_status(progress_ms=5000)
        status.version = foreign_version(2)
        _ = harness.receive(own_state(queue=queue, status=status))

        assert harness.session.connection_state is ConnectionState.ACTIVE
        assert harness.calls == [('load', '1001', 5000, True)]

    def test_remote_never_becomes_active(self, remote: SessionHarness) -> None:
        _ = remote.receive(own_state())

        assert not remote.session.is_active

    def test_losing_activity_stops_sound(self, active: SessionHarness) -> None:
        _ = active.receive(make_state())

        assert active.calls == [('stop',)]
        assert not active.session.is_active

        active.clear()
        _ = active.run(active.session.report_progress(9000, 200000))
        _ = active.run(active.session.report_finished())
        _ = active.run(active.session.report_paused(paused=True))

        assert active.sent == []

    def test_activate_is_idempotent(self, active: SessionHarness) -> None:
        _ = active.run(active.session.activate())

        assert active.sent == []

    def test_release_pauses_and_gives_up_activity(self, active: SessionHarness) -> None:
        _ = active.run(active.session.release())

        assert active.sent[0].update_playing_status.playing_status.paused
        assert 'updateActiveDevice' in active.sent[1].to_dict()
        assert active.sent[1].update_active_device.device_id_optional is None
        assert active.session.is_active

        response = make_state(active=False)
        _ = active.receive(response)

        assert not active.session.is_active
        assert active.calls[-1] == ('stop',)

    def test_transfer(self, active: SessionHarness) -> None:
        response = own_state()
        response.devices[0].capabilities = ynison_state.DeviceCapabilities(can_be_player=True)
        _ = active.receive(response)
        active.clear()
        active.advance(4000)
        _ = active.run(active.session.transfer_to(PLAYER_DEVICE_ID))

        assert active.sent[0].update_playing_status.playing_status.progress_ms == 5000
        assert active.sent[1].update_active_device.device_id_optional == PLAYER_DEVICE_ID

    def test_transfer_to_unknown_device(self, active: SessionHarness) -> None:
        with pytest.raises(YnisonError):
            _ = active.session.transfer_to('missing')
        with pytest.raises(YnisonUnsupportedError):
            _ = active.session.transfer_to(PLAYER_DEVICE_ID)

    def test_mute_events(self) -> None:
        harness = SessionHarness(settings=PlayerSettings(mute_events_if_passive=True))
        _ = harness.connect()

        assert harness.last.update_session_params.mute_events_if_passive

        _ = harness.receive(own_state())
        harness.clear()
        _ = harness.receive(make_state())

        assert harness.last.update_session_params.mute_events_if_passive


class TestConnectionState:
    def test_changes_after_events_are_collected(self, harness: SessionHarness, monkeypatch: pytest.MonkeyPatch) -> None:
        registry = harness.events.playback
        make_calls = registry.make_calls
        seen: List[ConnectionState] = []

        def spy(state: PlaybackState) -> List[Call]:
            seen.append(harness.session.connection_state)
            return make_calls(state)

        monkeypatch.setattr(registry, 'make_calls', spy)
        _ = harness.connect()
        _ = harness.receive(make_state(queue=make_queue(3)))

        assert seen == [ConnectionState.CONNECTING]
        assert harness.session.connection_state is ConnectionState.PASSIVE


class TestReconnect:
    def test_active_player_sends_its_state(self, active: SessionHarness) -> None:
        _ = active.run(active.session.lose_connection())
        assert active.session.connection_state is ConnectionState.CONNECTING
        assert active.calls == []

        _ = active.run(active.session.execute(NextTrackCommand()))
        assert active.calls == [('load', '1001', 0, False)]
        assert active.sent == []

        request = active.connect()

        assert request.update_full_state.is_currently_active
        assert request.player_action_timestamp_ms > 0
        assert request.update_full_state.player_state.player_queue.current_playable_index == 1

    def test_passive_player_sends_empty_state(self, harness: SessionHarness) -> None:
        request = harness.connect()

        assert not request.update_full_state.is_currently_active
        assert request.update_full_state.player_state.player_queue.playable_list == []

    def test_activity_was_taken_meanwhile(self, active: SessionHarness) -> None:
        _ = active.run(active.session.lose_connection())
        _ = active.connect()
        _ = active.receive(make_state())

        assert active.calls == [('stop',)]
        assert active.session.connection_state is ConnectionState.PASSIVE

    def test_activity_is_reclaimed_once(self, active: SessionHarness) -> None:
        _ = active.run(active.session.lose_connection())
        _ = active.connect()
        active.clear()
        _ = active.receive(make_state(active=False))

        assert active.sent[0].update_active_device.device_id_optional == CLIENT_DEVICE_ID
        assert 'updatePlayerState' in active.sent[1].to_dict()
        assert active.session.is_active
        assert active.calls == []

        active.clear()
        active.advance(6000)
        _ = active.receive(make_state(active=False))

        assert active.sent == []
        assert active.calls == [('stop',)]

    def test_edit_before_first_frame_is_delivered(self, active: SessionHarness) -> None:
        _ = active.run(active.session.lose_connection())
        _ = active.connect()
        connected = active.last.update_full_state.player_state
        _ = active.run(active.session.execute(NextTrackCommand()))
        active.clear()

        response = own_state()
        response.player_state = connected
        _ = active.receive(response)

        assert active.last.update_player_state.player_state.player_queue.current_playable_index == 1
        assert active.calls == []

    def test_disconnect_stops_sound(self, active: SessionHarness) -> None:
        _ = active.run(active.session.stop(is_resumable=False))

        assert active.calls == [('stop',)]
        assert active.session.connection_state is ConnectionState.DISCONNECTED

    def test_failure_keeps_playing(self, active: SessionHarness) -> None:
        _ = active.run(active.session.stop(is_resumable=True))

        assert active.calls == []
        assert active.connect().update_full_state.is_currently_active


class TestRemoteControlOfPlayer:
    def test_pause_and_resume(self, active: SessionHarness) -> None:
        status = make_playing_status(progress_ms=1000, paused=True)
        status.version = foreign_version(10)
        _ = active.receive(own_state(status=status))
        assert active.calls == [('pause',)]

        status = make_playing_status(progress_ms=1000, paused=False)
        status.version = foreign_version(11)
        _ = active.receive(own_state(status=status))
        assert active.calls == [('pause',), ('play',)]
        assert active.sent == []

    def test_seek(self, active: SessionHarness) -> None:
        status = make_playing_status(progress_ms=90000, paused=False)
        status.version = foreign_version(10)
        _ = active.receive(own_state(status=status))

        assert active.calls == [('seek', 90000)]

    def test_speed(self, active: SessionHarness) -> None:
        status = make_playing_status(progress_ms=1000, paused=False, playback_speed=1.5)
        status.version = foreign_version(10)
        _ = active.receive(own_state(status=status))

        assert active.calls == [('speed', 1.5)]

    def test_track_change(self, active: SessionHarness) -> None:
        queue = make_queue(3, 2)
        queue.version = foreign_version(10)
        status = make_playing_status(progress_ms=0, paused=False)
        status.version = foreign_version(10)
        _ = active.receive(own_state(queue=queue, status=status))

        assert active.calls == [('load', '1002', 0, False)]

    def test_queue_edit_keeps_sound(self, active: SessionHarness) -> None:
        queue = make_queue(5, 0)
        queue.version = foreign_version(10)
        status = make_playing_status(progress_ms=1000, paused=False)
        _ = active.receive(own_state(queue=queue, status=status))

        assert active.calls == []
        assert len(active.queues) == 1
        assert len(active.session.state.queue.items) == 5

    def test_server_pause_on_disconnect_is_ignored(self, active: SessionHarness) -> None:
        status = make_playing_status(progress_ms=1000, paused=True)
        status.version = ynison_state.UpdateVersion(
            device_id='server-paused-on-active-device-disconnecting', version=5, timestamp_ms=1
        )
        _ = active.receive(own_state(status=status))

        assert active.calls == []
        assert not active.last.update_playing_status.playing_status.paused

    def test_volume(self, active: SessionHarness) -> None:
        _ = active.receive(own_state(volume=0.25))
        _ = active.receive(own_state(volume=0.25))

        assert active.calls == [('volume', 0.25)]
        assert active.sent == []


class TestEchoAndRaces:
    def test_own_edit_echo_is_silent(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(NextTrackCommand()))
        echo = active.echo()
        active.clear()
        _ = active.receive(echo)

        assert (active.calls, active.sent, active.playbacks, active.errors) == ([], [], [], [])

    def test_stale_echo_does_not_roll_back(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(NextTrackCommand()))
        stale = active.echo()
        _ = active.run(active.session.execute(NextTrackCommand()))
        fresh = active.echo()
        active.clear()

        _ = active.receive(stale)
        assert active.session.state.queue.current_index == 2
        _ = active.receive(fresh)

        assert active.session.state.queue.current_index == 2
        assert (active.calls, active.sent, active.errors) == ([], [], [])

    def test_unversioned_status_echo_is_silent(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(PauseCommand()))
        echo = active.echo()
        _ = active.run(active.session.execute(PlayCommand()))
        active.clear()
        _ = active.receive(echo)

        assert active.calls == []
        assert not active.session.state.status.paused

    def test_foreign_edit_cancels_own(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(NextTrackCommand()))
        active.clear()

        queue = make_queue(2, 0)
        queue.playable_list[0].playable_id = 'other'
        queue.version = foreign_version(77)
        _ = active.receive(own_state(queue=queue))

        assert [type(error) for error in active.errors] == [YnisonConflictError]
        assert active.calls == [('load', 'other', 0, False)]
        assert active.last.update_player_state.player_state.player_queue.playable_list[0].playable_id == 'other'

    def test_volume_echo(self, active: SessionHarness) -> None:
        _ = active.run(active.session.report_volume(0.8))
        _ = active.run(active.session.report_volume(0.9))
        assert len(active.sent) == 2

        _ = active.receive(own_state(volume=0.8))
        _ = active.receive(own_state(volume=0.9))

        assert active.calls == []
        assert active.session.volume == 0.9
        assert len(active.sent) == 2

    def test_volume_noise_is_not_sent(self, active: SessionHarness) -> None:
        _ = active.run(active.session.report_volume(0.502))

        assert active.sent == []


class TestProgress:
    def test_expected_progress_is_not_sent(self, active: SessionHarness) -> None:
        for second in range(1, 30):
            active.advance(1000)
            _ = active.run(active.session.report_progress(1000 + second * 1000, 200000))

        assert active.sent == []
        assert active.playbacks == []

    def test_drift_is_sent(self, active: SessionHarness) -> None:
        active.advance(1000)
        _ = active.run(active.session.report_progress(60000, 200000))

        assert active.last.update_playing_status.playing_status.progress_ms == 60000

    @pytest.mark.parametrize(('position', 'expected'), [(250000, 200000), (-50, 0)])
    def test_progress_is_clamped(self, active: SessionHarness, position: int, expected: int) -> None:
        active.advance(5000)
        _ = active.run(active.session.report_progress(position, 200000))

        assert active.last.update_playing_status.playing_status.progress_ms == expected

    def test_progress_is_ignored_while_loading(self, active: SessionHarness) -> None:
        active.auto_finish = False
        output = active.run(active.session.execute(NextTrackCommand()))
        active.clear()
        _ = active.run(active.session.report_progress(150000, 200000))
        _ = active.run(active.session.report_finished())
        assert active.sent == []

        for call in output.calls:
            active.session.finish_call(call)
        _ = active.run(active.session.report_progress(100, 180000))

        assert active.last.update_playing_status.playing_status.duration_ms == 180000

    def test_offline_progress_is_dropped(self, active: SessionHarness) -> None:
        _ = active.run(active.session.lose_connection())
        _ = active.run(active.session.report_progress(60000, 200000))

        assert active.sent == []


class TestEndOfTrack:
    def test_next_track(self, active: SessionHarness) -> None:
        _ = active.run(active.session.report_finished())

        assert active.calls == [('load', '1001', 0, False)]
        assert active.last.update_player_state.player_state.status.progress_ms == 0

    def test_repeat_one(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(SetRepeatCommand(RepeatMode.ONE)))
        active.clear()
        _ = active.run(active.session.report_finished())
        assert active.calls == [('load', '1000', 0, False)]

        _ = active.run(active.session.execute(NextTrackCommand()))
        assert active.calls[-1] == ('load', '1001', 0, False)

    def test_restart_near_beginning_is_reported(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(SetRepeatCommand(RepeatMode.ONE)))
        _ = active.run(active.session.execute(SeekCommand(100)))
        active.clear()
        active.advance(50)
        _ = active.run(active.session.report_finished())

        assert [state.status.position_ms for state in active.playbacks] == [0]
        assert active.playbacks[0].status.timestamp_ms == active.now_ms
        assert active.playbacks[0].queue.current_index == 0

    def test_repeat_all_wraps(self, harness: SessionHarness) -> None:
        harness.become_active(size=2, current=1)
        _ = harness.run(harness.session.execute(SetRepeatCommand(RepeatMode.ALL)))
        _ = harness.run(harness.session.report_finished())

        assert harness.calls == [('load', '1000', 0, False)]

    def test_end_of_queue_pauses(self, harness: SessionHarness) -> None:
        harness.become_active(size=1)
        _ = harness.run(harness.session.report_finished())
        status = harness.last.update_playing_status.playing_status

        assert (status.paused, status.progress_ms, status.duration_ms) == (True, 200000, 200000)
        assert harness.calls == []

    def test_explicit_next_at_the_end_fails(self, harness: SessionHarness) -> None:
        harness.become_active(size=1)

        with pytest.raises(YnisonQueueBoundaryError):
            _ = harness.session.execute(NextTrackCommand())

    def test_errors_are_limited(self) -> None:
        harness = SessionHarness(settings=PlayerSettings(max_consecutive_errors=2))
        harness.become_active(size=10)

        for _ in range(3):
            item = harness.session.state.current_item
            assert item is not None
            _ = harness.run(harness.session.report_error(item, ValueError('fake')))

        assert [call[0] for call in harness.calls] == ['load', 'load', 'stop']
        assert len(harness.errors) == 3
        assert harness.session.state.status.paused

    def test_late_error_of_previous_item_is_not_skipped(self, active: SessionHarness) -> None:
        _ = active.run(active.session.report_error(QueueItem(id='old'), ValueError('fake')))

        assert active.calls == []
        assert len(active.errors) == 1


class TestWave:
    def start(self, *recommended: str) -> SessionHarness:
        harness = SessionHarness(has_queue_provider=True)
        harness.become_active()
        _ = harness.run(harness.session.execute(PlayQueueCommand(make_wave(*recommended))))
        return harness

    def test_recommendation_is_moved_into_queue(self) -> None:
        harness = self.start('w1', 'w2')
        playables = harness.last.update_player_state.player_state.player_queue
        assert [item.playable_id for item in playables.playable_list] == ['w0', 'w1']

        _ = harness.run(harness.session.report_finished())
        queue = harness.last.update_player_state.player_state.player_queue

        assert harness.calls[-1] == ('load', 'w1', 0, False)
        assert [item.playable_id for item in queue.playable_list] == ['w0', 'w1', 'w2']
        assert queue.current_playable_index == 1

    def test_prefetch(self) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None

        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w1'),)))
        _ = harness.run(harness.session.report_finished())

        assert harness.calls[-1] == ('load', 'w1', 0, False)

    def test_finish_waits_for_recommendations(self) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None
        output = harness.run(harness.session.report_finished())
        assert output.extend is None
        harness.clear()

        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w1'),)))

        assert harness.calls == [('load', 'w1', 0, False)]

    @pytest.mark.parametrize('is_finished', [True, False])
    def test_only_last_track_is_recommended(self, is_finished: bool) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None
        if is_finished:
            _ = harness.run(harness.session.report_finished())
        harness.clear()

        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w0'),)))

        assert harness.calls == ([('load', 'w0', 0, False)] if is_finished else [])
        assert [item.id for item in harness.session.state.queue.items] == (['w0', 'w0'] if is_finished else ['w0'])
        assert not harness.session.state.status.paused

    def test_last_track_is_requested_again_at_the_end(self) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None
        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w0'),)))

        output = harness.run(harness.session.report_finished())
        assert output.extend is not None
        _ = harness.run(harness.session.extend_queue(output.extend, (QueueItem(id='w0'),)))

        assert harness.calls[-1] == ('load', 'w0', 0, False)

    def test_no_more_recommendations(self) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None
        _ = harness.run(harness.session.report_finished())
        _ = harness.run(harness.session.extend_queue(requested, ()))

        assert harness.session.state.status.paused

    def test_result_for_replaced_queue_is_dropped(self) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None
        replacement = Queue.from_items((QueueItem(id='z'),))
        _ = harness.run(harness.session.execute(PlayQueueCommand(replacement)))
        harness.clear()
        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w1'),)))

        assert harness.sent == []
        assert harness.session.state.queue.wave is None

    def test_added_track_is_not_recommended_again(self) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None
        _ = harness.run(harness.session.execute(AddTracksCommand((QueueItem(id='w1'),))))
        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w1'), QueueItem(id='w2'))))

        queue = harness.session.state.queue
        assert queue.wave is not None
        assert [item.id for item in queue.items] == ['w0', 'w1']
        assert [item.id for item in queue.wave.recommended] == ['w2']

    def test_recommended_track_is_added_once(self) -> None:
        harness = self.start('w1', 'w2')
        _ = harness.run(harness.session.execute(AddTracksCommand((QueueItem(id='w1'),))))

        for _ in range(2):
            _ = harness.run(harness.session.report_finished())

        loaded = [call[1] for call in harness.calls if call[0] == 'load']
        assert loaded == ['w0', 'w1', 'w2']

    def test_remotely_added_recommendation_is_played_once(self) -> None:
        harness = self.start('w1', 'w2')
        message = harness.last.update_player_state.player_state.player_queue
        added = ynison_state.Playable().from_dict(message.playable_list[-1].to_dict())
        added.playable_id = 'w2'
        message.playable_list.insert(1, added)
        message.version = foreign_version(77)
        _ = harness.receive(own_state(queue=message))

        queue = harness.session.state.queue
        assert queue.wave is not None
        assert [item.id for item in queue.items] == ['w0', 'w2']
        assert [item.id for item in queue.wave.recommended] == ['w1']

    def test_waiting_player_repeats_played_track(self) -> None:
        harness = self.start('w1')
        _ = harness.run(harness.session.report_finished())
        requested = harness.output.extend
        assert requested is not None
        _ = harness.run(harness.session.report_finished())
        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w0'), QueueItem(id='w1'))))

        assert harness.calls[-1] == ('load', 'w0', 0, False)
        assert not harness.session.state.status.paused

    def test_waiting_player_continues_with_added_track(self) -> None:
        harness = self.start()
        requested = harness.output.extend
        assert requested is not None
        _ = harness.run(harness.session.report_finished())
        _ = harness.run(harness.session.execute(AddTracksCommand((QueueItem(id='w1'),))))
        _ = harness.run(harness.session.extend_queue(requested, (QueueItem(id='w1'),)))

        assert harness.calls[-1] == ('load', 'w1', 0, False)


class TestWindowHistory:
    def play(self, harness: SessionHarness, prefix: str, current: int = 500) -> ynison_state.PlayerQueue:
        items = tuple(QueueItem(id=f'{prefix}{index}') for index in range(1000))
        queue = Queue.from_items(items, current_index=current)
        _ = harness.run(harness.session.execute(PlayQueueCommand(queue)))

        return harness.last.update_player_state.player_state.player_queue

    def test_edit_of_previous_window(self, active: SessionHarness) -> None:
        window = self.play(active, 't')
        before = [item.id for item in active.session.state.queue.items]
        _ = active.run(active.session.execute(NextTrackCommand()))

        removed = window.playable_list.pop(0).playable_id
        window.current_playable_index -= 1
        window.version = foreign_version(77)
        _ = active.receive(own_state(queue=window))

        before.remove(removed)
        assert [item.id for item in active.session.state.queue.items] == before

    @pytest.mark.parametrize(('prefix', 'current'), [('t', 0), ('z', 500)])
    def test_edit_of_replaced_queue_is_dropped(self, active: SessionHarness, prefix: str, current: int) -> None:
        window = self.play(active, 't')
        _ = self.play(active, prefix, current)
        _ = active.receive(active.echo())
        before = active.session.state.queue
        active.clear()

        _ = window.playable_list.pop()
        window.version = foreign_version(77)
        _ = active.receive(own_state(queue=window))

        assert active.session.state.queue.items == before.items
        assert active.session.state.queue.current_index == current
        assert active.calls == []
        assert active.last.update_player_state.player_state.player_queue.playable_list[0].playable_id[0] == prefix

    def test_old_queue_can_be_started_later(self, active: SessionHarness) -> None:
        window = self.play(active, 't')
        _ = self.play(active, 'z')
        _ = active.receive(active.echo())
        active.advance(60_000)

        window.version = foreign_version(77)
        _ = active.receive(own_state(queue=window))

        assert [item.id for item in active.session.state.queue.items] == [
            playable.playable_id for playable in window.playable_list
        ]

    def test_edit_of_restarted_queue(self, active: SessionHarness) -> None:
        window = self.play(active, 't')
        _ = self.play(active, 't')

        removed = window.playable_list.pop().playable_id
        window.version = foreign_version(77)
        _ = active.receive(own_state(queue=window))

        ids = [item.id for item in active.session.state.queue.items]
        assert len(ids) == 999
        assert removed not in ids


class TestActiveCommands:
    def test_previous_rewinds_after_threshold(self, harness: SessionHarness) -> None:
        harness.become_active(current=1)
        harness.advance(5000)
        _ = harness.run(harness.session.execute(PreviousTrackCommand(force=False)))
        assert harness.calls == [('seek', 0)]

        _ = harness.run(harness.session.execute(PreviousTrackCommand(force=False)))
        assert harness.calls[-1] == ('load', '1000', 0, False)

    def test_play_index_and_expected_queue(self, active: SessionHarness) -> None:
        expected = active.session.state.queue
        _ = active.run(active.session.execute(PlayIndexCommand(2), expected))
        assert active.calls == [('load', '1002', 0, False)]

        _ = active.run(active.session.execute(RemoveItemsCommand((0,)), expected))
        with pytest.raises(YnisonConflictError):
            _ = active.session.execute(PlayIndexCommand(1), expected)

    def test_remove_current_loads_next(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(RemoveItemsCommand((0,))))

        assert active.calls == [('load', '1001', 0, False)]

    def test_shuffle_keeps_sound(self, active: SessionHarness) -> None:
        _ = active.run(active.session.execute(SetShuffleCommand(enabled=True)))
        shuffle = active.last.update_player_state.player_state.player_queue.shuffle_optional

        assert sorted(shuffle.playable_indices) == [0, 1, 2]
        assert active.calls == []

    def test_long_queue_is_sent_as_window(self, active: SessionHarness) -> None:
        items = tuple(QueueItem(id=str(index)) for index in range(1000))
        _ = active.run(active.session.execute(PlayQueueCommand(Queue.from_items(items, current_index=500))))

        assert len(active.last.update_player_state.player_state.player_queue.playable_list) == WINDOW_SIZE
        assert len(active.session.state.queue.items) == 1000

    def test_start_needs_provider(self, active: SessionHarness) -> None:
        with pytest.raises(YnisonUnsupportedError):
            _ = active.session.execute(StartCommand(Source.album('1')))

    def test_start_requests_build(self) -> None:
        harness = SessionHarness(has_queue_provider=True)
        harness.become_active()
        command = StartCommand(Source.album('1'))

        assert harness.session.execute(command).build == command

    def test_play_queue_takes_over_when_nobody_is_active(self, harness: SessionHarness) -> None:
        _ = harness.connect()
        _ = harness.receive(make_state(active=False))
        _ = harness.run(harness.session.execute(PlayQueueCommand(Queue.from_items((QueueItem(id='z'),)))))
        interception = ynison_state.PutYnisonStateRequestActivityInterceptionType.INTERCEPT_IF_NO_ONE_ACTIVE

        assert harness.last.activity_interception_type == interception

        _ = harness.receive(harness.echo())

        assert harness.calls == [('load', 'z', 0, False)]


class TestClock:
    """Команда выполняется за один момент времени, даже если часы идут между шагами."""

    def test_seek_position_is_exact(self, active: SessionHarness, remote: SessionHarness) -> None:
        for harness in (active, remote):
            harness.tick_ms = 7
            _ = harness.run(harness.session.execute(SeekCommand(42000)))

            assert harness.last.update_playing_status.playing_status.progress_ms == 42000

    def test_next_track_starts_from_zero(self, active: SessionHarness) -> None:
        active.tick_ms = 7
        _ = active.run(active.session.execute(NextTrackCommand()))

        assert active.calls == [('load', '1001', 0, False)]
        assert active.last.update_player_state.player_state.status.progress_ms == 0


class TestRemote:
    def test_edits_build_on_each_other(self, remote: SessionHarness) -> None:
        _ = remote.run(remote.session.execute(SeekCommand(50000)))
        _ = remote.run(remote.session.execute(SetSpeedCommand(1.5)))
        status = remote.last.update_playing_status.playing_status

        assert (status.progress_ms, status.playback_speed) == (50000, 1.5)
        assert len(remote.playbacks) == 2

    def test_queue_edit_keeps_unknown_fields(self, remote: SessionHarness) -> None:
        response = make_state()
        data = response.to_dict()
        player_state = data['playerState']
        assert isinstance(player_state, dict)
        queue: object = player_state['playerQueue']
        assert isinstance(queue, dict)
        queue['futureField'] = {'fake': 1}
        queue['version'] = {'deviceId': PLAYER_DEVICE_ID, 'version': '9', 'timestampMs': '1'}
        _ = remote.run(remote.session.receive(remote.adapter.decode(dict(data), remote.now_ms)))
        output = remote.session.execute(AddTracksCommand((QueueItem(id='new'),)))
        update = output.payloads[0]['updatePlayerState']
        assert isinstance(update, dict)

        assert update['playerState']['playerQueue']['futureField'] == {'fake': 1}
        assert update['playerState']['playerQueue']['playableList'][-1]['playableId'] == 'new'

    def test_status_commands_need_active_device(self, remote: SessionHarness) -> None:
        _ = remote.receive(make_state(active=False))

        with pytest.raises(YnisonNoActiveDeviceError):
            _ = remote.session.execute(SeekCommand(1))

    def test_foreign_queue_beats_pending_edit(self, remote: SessionHarness) -> None:
        _ = remote.run(remote.session.execute(SetShuffleCommand(enabled=True)))
        queue = make_queue(1)
        queue.version = foreign_version(55)
        _ = remote.receive(make_state(queue=queue))

        assert [type(error) for error in remote.errors] == [YnisonConflictError]
        assert len(remote.session.state.queue.items) == 1

    def test_rejected_edit_is_rolled_back(self, remote: SessionHarness) -> None:
        before = remote.session.state.queue
        _ = remote.run(remote.session.execute(RemoveItemsCommand((1,))))
        remote.session.reject_edits()
        _ = remote.receive(make_state(status=make_playing_status(paused=False)))

        assert remote.session.state.queue.items == before.items
        assert not remote.session.has_pending_edits()
