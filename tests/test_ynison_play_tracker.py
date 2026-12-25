from dataclasses import replace
from typing import List, Optional, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import BadRequestError, NetworkError, UnauthorizedError
from yandex_music.ynison._reports.delivery import Delivery
from yandex_music.ynison._reports.feedback_delivery import FeedbackDelivery
from yandex_music.ynison._reports.outbox import Outbox
from yandex_music.ynison._reports.play_delivery import PlayDelivery
from yandex_music.ynison._reports.play_event import PlayEvent, PlayEventKind
from yandex_music.ynison._reports.play_tracker import PlayTracker
from yandex_music.ynison._reports.progress_delivery import ProgressDelivery
from yandex_music.ynison._reports.report_factory import make_deliveries
from yandex_music.ynison._reports.tracked_play import ChangeReason
from yandex_music.ynison.playback import (
    Analytics,
    ItemType,
    PlaybackState,
    PlaybackStatus,
    Queue,
    QueueItem,
    RepeatMode,
    Source,
    WaveSession,
)

START_MS = 1_704_110_400_000
DURATION_MS = 180_000


class Scenario:
    """Плеер с управляемыми часами: меняет состояние и передаёт его учёту."""

    def __init__(self, queue: Optional[Queue] = None) -> None:
        self.now_ms = START_MS
        self.queue = queue if queue is not None else make_queue()
        self.status = PlaybackStatus(duration_ms=DURATION_MS, paused=False, timestamp_ms=START_MS)
        self.events: List[PlayEvent] = []
        self._count = 0
        self._tracker = PlayTracker(self._make_id)

    def _make_id(self) -> str:
        self._count += 1
        return f'play-{self._count}'

    @property
    def summary(self) -> List[Tuple[str, str, Optional[str]]]:
        return [
            (event.play.id, event.kind.value, event.reason.value if event.reason is not None else None)
            for event in self.events
            if event.kind is not PlayEventKind.PROGRESS
        ]

    @property
    def last(self) -> PlayEvent:
        return self.events[-1]

    def observe(self, is_active: bool = True) -> None:
        state = PlaybackState(queue=self.queue, status=self.status)
        self.events.extend(self._tracker.observe(state, is_active, self.now_ms))

    def observe_at(self, at_ms: int, queue: Queue) -> None:
        state = PlaybackState(queue=queue, status=self.status)
        self.events.extend(self._tracker.observe(state, is_active=True, at_ms=at_ms))

    def poll(self) -> None:
        state = PlaybackState(queue=self.queue, status=self.status)
        self.events.extend(self._tracker.poll(state, is_active=True, now_ms=self.now_ms))

    def finish(self) -> None:
        state = PlaybackState(queue=self.queue, status=self.status)
        self.events.extend(self._tracker.finish(state, self.now_ms))

    def interrupt(self) -> None:
        self.events.extend(self._tracker.interrupt(self.now_ms))

    def wait(self, delta_ms: int) -> None:
        self.now_ms += delta_ms

    def set_status(self, position_ms: int, paused: bool = False) -> None:
        self.change_status(position_ms, paused)
        self.observe()

    def measure(self, position_ms: int) -> None:
        previous = PlaybackState(queue=self.queue, status=self.status)
        self.change_status(position_ms, self.status.paused)
        state = PlaybackState(queue=self.queue, status=self.status)
        self.events.extend(self._tracker.measure(previous, state, self.now_ms))

    def change_status(self, position_ms: int, paused: bool = False) -> None:
        self.status = replace(self.status, position_ms=position_ms, paused=paused, timestamp_ms=self.now_ms)

    def select(self, index: int) -> None:
        self.queue = replace(self.queue, current_index=index)
        self.set_status(0)


def make_queue(size: int = 3, current: int = 0, repeat_mode: RepeatMode = RepeatMode.NONE) -> Queue:
    items = [QueueItem(str(number + 1), album_id='500', duration_ms=DURATION_MS) for number in range(size)]

    return Queue.from_items(items, source=Source.album('500'), current_index=current, repeat_mode=repeat_mode)


def make_wave_queue(current: int = 0, batch_id: Optional[str] = 'batch-1') -> Queue:
    source = Source.wave(['fake:one', 'fake:two'])
    items = [QueueItem('1', '500', batch_id=batch_id), QueueItem('2', '500', batch_id='batch-1')]

    return Queue.from_items(items, source=source, current_index=current, wave=WaveSession('fake-session', source.seeds))


@pytest.fixture
def scenario() -> Scenario:
    result = Scenario()
    result.observe()

    return result


class TestPlayTracker:
    def test_natural_end(self, scenario: Scenario) -> None:
        scenario.wait(DURATION_MS)
        scenario.select(1)

        assert scenario.summary == [
            ('play-1', 'started', None),
            ('play-1', 'ended', 'finish'),
            ('play-2', 'started', None),
        ]
        ended = scenario.events[-2].play
        assert (ended.played_ms, ended.position_ms, ended.was_seeked) == (DURATION_MS, DURATION_MS, False)

    @pytest.mark.parametrize(('index', 'reason'), [(2, 'skip'), (0, 'back_skip'), (3, 'other_track')])
    def test_track_change(self, index: int, reason: str) -> None:
        scenario = Scenario(make_queue(size=4, current=1))
        scenario.observe()
        scenario.wait(10_000)

        scenario.select(index)

        assert scenario.summary[1] == ('play-1', 'ended', reason)
        assert scenario.events[-2].play.played_ms == 10_000

    def test_wave_recommendation_is_next(self) -> None:
        scenario = Scenario(make_wave_queue(current=1))
        scenario.observe()
        scenario.wait(10_000)
        scenario.queue = replace(scenario.queue, items=(*scenario.queue.items, QueueItem('3')))

        scenario.select(2)

        assert scenario.summary[1] == ('play-1', 'ended', 'skip')

    def test_new_queue(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.queue = replace(make_queue(current=1), generation=1)
        scenario.set_status(0)

        assert scenario.summary[1:] == [('play-1', 'ended', 'other_track'), ('play-2', 'started', None)]

    def test_same_track_in_new_queue(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.queue = replace(scenario.queue, generation=1)
        scenario.set_status(0)

        assert scenario.summary[1:] == [('play-1', 'ended', 'other_track'), ('play-2', 'started', None)]

    def test_queue_edit_keeps_play(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        items = scenario.queue.items
        scenario.queue = replace(scenario.queue, items=(QueueItem('9'), *items), current_index=1, generation=1)
        scenario.set_status(10_000)

        assert scenario.summary == [('play-1', 'started', None)]

    @pytest.mark.parametrize(('size', 'repeat_mode'), [(3, RepeatMode.ONE), (1, RepeatMode.ALL)])
    def test_repeat(self, size: int, repeat_mode: RepeatMode) -> None:
        scenario = Scenario(make_queue(size=size, repeat_mode=repeat_mode))
        scenario.observe()
        scenario.wait(DURATION_MS)

        scenario.set_status(0)

        assert scenario.summary[1:] == [('play-1', 'ended', 'finish'), ('play-2', 'started', None)]
        assert [event.play.is_repeated for event in scenario.events] == [False, repeat_mode is RepeatMode.ONE, False]

    @pytest.mark.parametrize('late_ms', [500, 1_500, 4_000])
    def test_repeat_is_found_by_poll_before_event(self, late_ms: int) -> None:
        scenario = Scenario(make_queue(repeat_mode=RepeatMode.ONE))
        scenario.observe()
        scenario.wait(DURATION_MS)
        scenario.change_status(0)
        restarted_ms = scenario.now_ms

        scenario.wait(late_ms)
        scenario.poll()
        scenario.observe_at(restarted_ms, scenario.queue)

        assert scenario.summary[1:] == [('play-1', 'ended', 'finish'), ('play-2', 'started', None)]
        assert [event.at_ms for event in scenario.events[1:]] == [restarted_ms, restarted_ms]
        assert scenario.events[1].play.played_ms == DURATION_MS

    def test_same_queue_restart_is_found_by_poll(self, scenario: Scenario) -> None:
        scenario.wait(60_000)
        scenario.queue = replace(scenario.queue, generation=1)
        scenario.change_status(0)
        scenario.wait(4_000)
        scenario.poll()

        assert scenario.summary[1:] == [('play-1', 'ended', 'other_track'), ('play-2', 'started', None)]
        assert scenario.events[1].play.played_ms == 60_000

    @pytest.mark.parametrize('next_index', [0, 1])
    def test_finish_before_expected_duration(self, next_index: int) -> None:
        scenario = Scenario(make_queue(repeat_mode=RepeatMode.ONE if next_index == 0 else RepeatMode.NONE))
        scenario.observe()
        scenario.wait(170_000)
        scenario.finish()
        scenario.wait(3_000)
        scenario.poll()
        scenario.observe()

        assert scenario.summary[1:] == [('play-1', 'ended', 'finish')]
        assert scenario.last.play.played_ms == 170_000
        assert scenario.last.play.is_repeated == (next_index == 0)

        scenario.select(next_index)

        assert scenario.summary[2:] == [('play-2', 'started', None)]

    def test_finish_after_unseen_jump(self) -> None:
        scenario = Scenario(make_queue(repeat_mode=RepeatMode.ONE))
        scenario.observe()
        scenario.wait(10_000)
        scenario.measure(179_500)
        scenario.wait(500)
        scenario.finish()
        scenario.change_status(0)
        scenario.wait(4_000)
        scenario.poll()

        assert scenario.summary[1:] == [('play-1', 'ended', 'finish'), ('play-2', 'started', None)]
        ended = scenario.events[1].play
        assert (ended.played_ms, ended.was_seeked, ended.is_repeated) == (10_500, True, True)

    def test_seek_back_after_finish(self) -> None:
        scenario = Scenario(make_wave_queue(current=1))
        scenario.observe()
        scenario.wait(DURATION_MS)
        scenario.finish()
        scenario.set_status(50_000)

        assert scenario.summary[1:] == [('play-1', 'ended', 'finish'), ('play-2', 'started', None)]

    def test_double_speed_is_real_time(self) -> None:
        scenario = Scenario()
        scenario.status = replace(scenario.status, speed=2.0)
        scenario.observe()
        scenario.wait(60_000)
        scenario.select(1)

        ended = scenario.events[-2].play
        assert (ended.played_ms, ended.position_ms) == (60_000, 120_000)

    def test_speed_change(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.status = replace(scenario.status, speed=2.0)
        scenario.set_status(10_000)
        scenario.wait(10_000)
        scenario.measure(30_000)
        scenario.wait(5_000)
        scenario.interrupt()

        play = scenario.last.play
        assert (play.played_ms, play.position_ms, play.was_seeked) == (25_000, 40_000, False)

    def test_slow_load_is_not_counted(self, scenario: Scenario) -> None:
        scenario.wait(5_000)
        scenario.poll()
        scenario.wait(3_000)
        scenario.measure(0)
        scenario.poll()
        scenario.wait(10_000)
        scenario.interrupt()

        play = scenario.last.play
        assert (play.played_ms, play.position_ms, play.was_seeked) == (10_000, 10_000, False)

    @pytest.mark.parametrize('is_measured', [False, True])
    def test_seek_back_is_found_before_event(self, is_measured: bool) -> None:
        scenario = Scenario()
        scenario.observe()
        scenario.wait(60_000)
        scenario.change_status(20_000)
        seeked_ms = scenario.now_ms
        scenario.wait(5_000)
        if is_measured:
            scenario.measure(25_000)
        else:
            scenario.poll()
        scenario.observe_at(seeked_ms, scenario.queue)
        scenario.wait(25_000)
        scenario.select(1)

        ended = scenario.events[-2].play
        assert (ended.played_ms, ended.position_ms, ended.was_seeked) == (90_000, 50_000, True)

    def test_seek_back_inside_played_part(self, scenario: Scenario) -> None:
        scenario.wait(100_000)
        scenario.set_status(50_000)
        scenario.wait(5_000)
        scenario.interrupt()

        play = scenario.last.play
        assert (play.played_ms, play.position_ms, play.was_seeked) == (105_000, 55_000, True)

    def test_end_of_queue(self) -> None:
        scenario = Scenario(make_queue(size=1))
        scenario.observe()
        scenario.wait(DURATION_MS)
        scenario.set_status(DURATION_MS, paused=True)
        scenario.wait(60_000)
        scenario.observe()

        assert scenario.summary == [('play-1', 'started', None), ('play-1', 'ended', 'finish')]

        scenario.set_status(0)

        assert scenario.summary[2:] == [('play-2', 'started', None)]

    def test_skip_at_end_of_queue(self) -> None:
        scenario = Scenario(make_queue(size=1))
        scenario.observe()
        scenario.wait(10_000)
        scenario.set_status(DURATION_MS, paused=True)

        assert scenario.last.reason is ChangeReason.SKIP
        assert (scenario.last.play.played_ms, scenario.last.play.position_ms) == (10_000, 10_000)

    def test_pause_is_not_counted(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.set_status(10_000, paused=True)
        scenario.wait(50_000)
        scenario.set_status(10_000)
        scenario.wait(5_000)
        scenario.interrupt()

        assert scenario.last.play.played_ms == 15_000
        assert scenario.last.play.was_paused
        assert not scenario.last.play.was_seeked

    def test_seek_is_not_counted(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.set_status(100_000)
        scenario.wait(5_000)
        scenario.set_status(20_000)
        scenario.wait(5_000)
        scenario.interrupt()

        play = scenario.last.play
        assert (play.played_ms, play.position_ms, play.was_seeked) == (20_000, 25_000, True)

    def test_buffering_is_not_counted(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.measure(4_000)
        scenario.interrupt()

        play = scenario.last.play
        assert (play.played_ms, play.position_ms, play.was_seeked) == (4_000, 4_000, False)

    def test_paused_track_is_not_started(self) -> None:
        scenario = Scenario()
        scenario.set_status(0, paused=True)
        scenario.select(1)
        scenario.interrupt()

        assert scenario.summary == [('play-1', 'started', None), ('play-1', 'ended', 'in_progress')]
        assert scenario.last.play.item.id == '2'

    def test_inactive_device_is_ignored(self) -> None:
        scenario = Scenario()
        scenario.observe(is_active=False)

        assert scenario.events == []

    def test_device_loses_activity(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.observe(is_active=False)
        scenario.wait(10_000)
        scenario.observe(is_active=False)

        assert scenario.summary == [('play-1', 'started', None), ('play-1', 'ended', 'in_progress')]
        assert scenario.last.play.played_ms == 10_000

    @pytest.mark.parametrize('item_type', [ItemType.LOCAL_TRACK, ItemType.INFINITE, ItemType.VIDEO_CLIP])
    def test_other_items_are_ignored(self, item_type: ItemType) -> None:
        scenario = Scenario(Queue.from_items([QueueItem('1', type=item_type)]))
        scenario.observe()

        assert scenario.events == []

    def test_outdated_state_is_ignored(self, scenario: Scenario) -> None:
        scenario.wait(10_000)
        scenario.select(1)
        count = len(scenario.events)

        scenario.observe_at(scenario.now_ms - 1, make_queue(current=0))

        assert len(scenario.events) == count

    def test_progress_interval(self, scenario: Scenario) -> None:
        for _ in range(14):
            scenario.wait(5_000)
            scenario.poll()

        progress = [event for event in scenario.events if event.kind is PlayEventKind.PROGRESS]
        assert [event.play.position_ms for event in progress] == [30_000, 60_000]

    def test_progress_on_pause(self, scenario: Scenario) -> None:
        scenario.wait(7_000)
        scenario.set_status(7_000, paused=True)
        scenario.wait(60_000)
        scenario.observe()

        progress = [event for event in scenario.events if event.kind is PlayEventKind.PROGRESS]
        assert [event.play.position_ms for event in progress] == [7_000]


class TestReportFactory:
    @staticmethod
    def _split(deliveries: List[Delivery]) -> Tuple[List[str], List[FeedbackDelivery]]:
        feedback = [item for item in deliveries if isinstance(item, FeedbackDelivery)]

        return [type(item).__name__ for item in deliveries], feedback

    @staticmethod
    def _get_play(deliveries: List[Delivery]) -> PlayDelivery:
        delivery = deliveries[0]
        assert isinstance(delivery, PlayDelivery)

        return delivery

    def test_album(self, scenario: Scenario) -> None:
        scenario.wait(10_500)
        scenario.select(1)

        start = self._get_play(make_deliveries(scenario.events[0], 'fake-from')).play
        end = self._get_play(make_deliveries(scenario.events[1], 'fake-from')).play

        assert (start.from_, start.play_id, start.track_id, start.album_id) == ('fake-from', 'play-1', '1', '500')
        assert (start.total_played_seconds, start.end_position_seconds, start.change_reason) == (0, 0, None)
        assert (start.context, start.context_item, start.playlist_id) == ('album', '500', None)
        assert start.track_length_seconds == 180
        assert start.timestamp == '2024-01-01T12:00:00.000Z'
        assert (end.play_id, end.change_reason) == ('play-1', 'skip')
        assert (end.total_played_seconds, end.end_position_seconds) == (10.5, 10.5)
        assert (end.start_timestamp, end.timestamp) == ('2024-01-01T12:00:00.000Z', '2024-01-01T12:00:10.500Z')

    @pytest.mark.parametrize(
        ('source', 'expected'),
        [
            (Source.playlist('100:3'), ('playlist', '100:3', '100:3')),
            (Source.playlist('fake-uuid'), ('playlist', 'fake-uuid', None)),
            (Source.artist('700'), ('artist', '700', None)),
            (Source.similar_tracks('1'), ('various', None, None)),
            (None, ('various', None, None)),
        ],
    )
    def test_context(self, source: Optional[Source], expected: Tuple[str, Optional[str], Optional[str]]) -> None:
        scenario = Scenario(Queue.from_items([QueueItem('1')], source=source))
        scenario.observe()

        play = self._get_play(make_deliveries(scenario.last, 'fake-from')).play

        assert (play.context, play.context_item, play.playlist_id) == expected

    def test_analytics(self) -> None:
        queue = Queue.from_items([QueueItem('1', analytics=Analytics('item-from'))])
        scenario = Scenario(replace(queue, analytics=Analytics('queue-from', 'fake-navigation', 'fake-action')))
        scenario.observe()

        play = self._get_play(make_deliveries(scenario.last, 'fake-from')).play

        assert (play.from_, play.navigation_id, play.playback_action_id) == (
            'item-from',
            'fake-navigation',
            'fake-action',
        )

    def test_wave_start(self) -> None:
        scenario = Scenario(make_wave_queue())
        scenario.observe()

        deliveries = make_deliveries(scenario.last, 'fake-from')
        names, (radio, track) = self._split(deliveries)
        play = self._get_play(deliveries).play

        assert names == ['PlayDelivery', 'FeedbackDelivery', 'FeedbackDelivery']
        assert (radio.session_id, radio.event.type, radio.batch_id) == ('fake-session', 'radioStarted', None)
        assert (radio.event.from_, track.event.from_) == ('fake-from', None)
        assert (track.event.type, track.event.track_id, track.batch_id) == ('trackStarted', '1:500', 'batch-1')
        assert (play.context, play.context_item) == ('radio', 'fake:one,fake:two')
        assert (play.radio_session_id, play.batch_id, play.is_live_playable_index) == ('fake-session', 'batch-1', True)

    def test_wave_is_started_once(self) -> None:
        first = Scenario(make_wave_queue())
        first.observe()
        second = Scenario(make_wave_queue(current=1))
        second.observe()

        for deliveries in (
            make_deliveries(first.last, 'fake-from', is_wave_started=True),
            make_deliveries(second.last, 'fake-from'),
        ):
            assert [item.event.type for item in self._split(deliveries)[1]] == ['trackStarted']

    def test_wave_after_album(self) -> None:
        album_part = Scenario(make_wave_queue(batch_id=None))
        album_part.observe()
        wave_part = Scenario(make_wave_queue(current=1, batch_id=None))
        wave_part.observe()

        assert self._split(make_deliveries(album_part.last, 'fake-from'))[1] == []
        feedback = self._split(make_deliveries(wave_part.last, 'fake-from'))[1]
        assert [item.event.type for item in feedback] == ['radioStarted', 'trackStarted']

    @pytest.mark.parametrize(('played_ms', 'expected'), [(DURATION_MS, 'trackFinished'), (10_000, 'skip')])
    def test_wave_end(self, played_ms: int, expected: str) -> None:
        scenario = Scenario(make_wave_queue())
        scenario.observe()
        scenario.wait(played_ms)
        scenario.select(1)

        names, (feedback,) = self._split(make_deliveries(scenario.events[-2], 'fake-from'))

        assert names == ['PlayDelivery', 'FeedbackDelivery', 'ProgressDelivery']
        assert (feedback.event.type, feedback.event.total_played_seconds) == (expected, played_ms / 1000)
        assert feedback.event.track_length_seconds == (180 if expected == 'trackFinished' else None)

    def test_interrupted_wave_has_no_feedback(self) -> None:
        scenario = Scenario(make_wave_queue())
        scenario.observe()
        scenario.wait(10_000)
        scenario.interrupt()

        assert self._split(make_deliveries(scenario.last, 'fake-from'))[1] == []

    def test_uploaded_track_has_no_feedback(self) -> None:
        item = QueueItem('00000000-0000-4000-8000-000000000000', batch_id='batch-1')
        scenario = Scenario(Queue.from_items([item], wave=WaveSession('fake-session')))
        scenario.observe()

        assert self._split(make_deliveries(scenario.last, 'fake-from'))[1] == []

    def test_progress(self, scenario: Scenario) -> None:
        scenario.wait(30_900)
        scenario.poll()

        (delivery,) = make_deliveries(scenario.last, 'fake-from')

        assert isinstance(delivery, ProgressDelivery)
        assert (delivery.track_id, delivery.position_sec, delivery.duration_sec) == ('1', 30, 180)
        assert not delivery.is_finished


class TestOutbox:
    @staticmethod
    def _make_progress(track_id: str, position_sec: int) -> ProgressDelivery:
        return ProgressDelivery(track_id, position_sec, 180, 'fake')

    def test_order(self) -> None:
        outbox = Outbox()
        first, second = self._make_progress('1', 1), self._make_progress('2', 1)
        outbox.extend([first, second])

        assert outbox.peek() is first
        outbox.complete(first)
        assert outbox.peek() is second

    def test_position_replaces_previous(self) -> None:
        outbox = Outbox()
        latest = self._make_progress('1', 60)
        outbox.extend([self._make_progress('1', 30), self._make_progress('2', 30), latest])

        assert len(outbox) == 2
        outbox.complete(self._make_progress('1', 30))
        assert len(outbox) == 2

    def test_size_is_limited(self) -> None:
        outbox = Outbox()
        outbox.extend([self._make_progress(str(number), 1) for number in range(150)])

        first = outbox.peek()
        assert len(outbox) == 100
        assert isinstance(first, ProgressDelivery)
        assert first.track_id == '50'

    def test_displaced_reports_are_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        outbox = Outbox()

        with caplog.at_level('WARNING', 'yandex_music.ynison'):
            outbox.extend([self._make_progress(f'secret-{number}', 1) for number in range(103)])

        records = [record for record in caplog.records if record.name == 'yandex_music.ynison']
        assert [record.levelname for record in records] == ['WARNING']
        assert ': 3' in caplog.text
        assert 'secret' not in caplog.text

    def test_network_error_is_retried_for_five_minutes(self) -> None:
        outbox = Outbox()
        delivery = self._make_progress('1', 1)
        outbox.extend([delivery])

        assert not outbox.fail(delivery, NetworkError('fake'), now_sec=1000)
        for _ in range(500):
            assert not outbox.fail(delivery, NetworkError('fake'), now_sec=1299)

        assert outbox.fail(delivery, NetworkError('fake'), now_sec=1300)
        assert len(outbox) == 0

    def test_retry_period_is_counted_for_each_report(self) -> None:
        outbox = Outbox()
        first, second = self._make_progress('1', 1), self._make_progress('2', 1)
        outbox.extend([first, second])

        _ = outbox.fail(first, NetworkError('fake'), now_sec=1000)
        assert outbox.fail(first, NetworkError('fake'), now_sec=1300)
        assert not outbox.fail(second, NetworkError('fake'), now_sec=1301)

    @pytest.mark.parametrize('error', [BadRequestError('fake'), UnauthorizedError('fake')])
    def test_rejected_report_is_dropped(self, error: BadRequestError) -> None:
        outbox = Outbox()
        delivery = self._make_progress('1', 1)
        outbox.extend([delivery])

        assert outbox.fail(delivery, error, now_sec=1000)
        assert outbox.peek() is None
