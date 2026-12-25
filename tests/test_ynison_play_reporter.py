import asyncio
import threading
import time
from dataclasses import replace
from typing import Awaitable, Callable, Dict, Iterator, List, Optional, Union

import pytest
from typing_extensions import override

pytest.importorskip('betterproto')
pytest.importorskip('websockets')
pytest.importorskip('aiohttp')

from yandex_music.exceptions import NetworkError
from yandex_music.ynison import PlayReporter, PlayReporterAsync, YnisonPlayer, YnisonPlayerAsync
from yandex_music.ynison._reports.delivery import Delivery
from yandex_music.ynison._reports.play_tracker import PlayTracker
from yandex_music.ynison._reports.reporter_base import PlayReporterBase
from yandex_music.ynison.playback import DeviceProfile, Queue, QueueItem, RepeatMode, Source, WaveSession

from .ynison_api_fake import FakeApi, make_track
from .ynison_drivers import AsyncDriver, Driver, SyncDriver
from .ynison_fake_clock import FakeClock
from .ynison_fake_server import (
    CLIENT_DEVICE_ID,
    PLAYER_DEVICE_ID,
    FakeYnisonServer,
    SharedState,
    make_state,
    wait_until,
)
from .ynison_session_harness import RecordingHandler

FEEDBACK_PATH = '/rotor/session/fake-session/feedback'
PROGRESS_PATH = '/streams/progress/save-current'
BLOCK_TIMEOUT = 60.0


class SlowHandler(RecordingHandler):
    """Плеер, загрузку трека в котором можно задержать."""

    def __init__(self) -> None:
        super().__init__()
        self.can_load = threading.Event()
        self.can_load.set()

    @override
    def load(self, item: QueueItem, position_ms: int, paused: bool) -> Optional[Awaitable[None]]:
        _ = super().load(item, position_ms, paused)
        _ = self.can_load.wait(BLOCK_TIMEOUT)

        return None


class SlowHandlerAsync(SlowHandler):
    """Асинхронный плеер, загрузку трека в котором можно задержать."""

    @override
    def load(self, item: QueueItem, position_ms: int, paused: bool) -> Optional[Awaitable[None]]:
        self.calls.append(('load', item.id, position_ms, paused))

        return self._wait_load()

    async def _wait_load(self) -> None:
        _ = await asyncio.get_running_loop().run_in_executor(None, self.can_load.wait, BLOCK_TIMEOUT)


class Stand:
    """Подключённый плеер с репортёром."""

    def __init__(self, kind: str, server: FakeYnisonServer, api: FakeApi) -> None:
        self.api = api
        self.reporter: Union[PlayReporter, PlayReporterAsync]
        self._loop = asyncio.new_event_loop()
        self.handler = SlowHandler() if kind == 'sync' else SlowHandlerAsync()
        profile = DeviceProfile('Test Player', volume=0.5)

        if kind == 'sync':
            player = YnisonPlayer('fake', self.handler, profile, CLIENT_DEVICE_ID)
            _ = server.patch_client(player)
            self.driver: Driver = SyncDriver(player)
            self.reporter = PlayReporter(api.make_client(), player)
        else:
            player_async = YnisonPlayerAsync('fake', self.handler, profile, CLIENT_DEVICE_ID)
            _ = server.patch_client(player_async)
            driver = AsyncDriver(player_async)
            self._loop.close()
            self._loop = driver._loop
            self.driver = driver
            self.reporter = PlayReporterAsync(api.make_client_async(), player_async)

    def set_running(self, is_running: bool) -> None:
        reporter = self.reporter
        if isinstance(reporter, PlayReporter):
            (reporter.start if is_running else reporter.stop)()
            return

        coroutine = reporter.start() if is_running else reporter.stop()
        asyncio.run_coroutine_threadsafe(coroutine, self._loop).result(10)

    def poll(self) -> None:
        if isinstance(self.reporter, PlayReporter):
            self.reporter._poll()
        else:
            asyncio.run_coroutine_threadsafe(_poll(self.reporter), self._loop).result(10)

    def close(self) -> None:
        self.set_running(is_running=False)
        self.driver.close()

    @property
    def plays(self) -> List[Dict[str, object]]:
        result: List[Dict[str, object]] = []
        for call in self.api.get_calls('/plays'):
            events = call.body['plays']
            assert isinstance(events, list)
            result.extend(events)

        return result

    def wait_plays(self, count: int) -> None:
        wait_until(lambda: len(self.plays) >= count)


@pytest.fixture
def api() -> FakeApi:
    result = FakeApi()
    result.reply('/plays', 'ok')
    result.reply(FEEDBACK_PATH, {})
    result.reply(PROGRESS_PATH, 'ok')
    result.reply('/tracks', [make_track('1')])

    return result


@pytest.fixture(autouse=True)
def clock(monkeypatch: pytest.MonkeyPatch) -> FakeClock:
    result = FakeClock()
    monkeypatch.setattr(time, 'time', result)

    return result


@pytest.fixture
def server() -> Iterator[FakeYnisonServer]:
    shared = SharedState(make_state(active=False))
    shared.get_device(PLAYER_DEVICE_ID).capabilities.can_be_player = True
    fake = FakeYnisonServer()
    fake.default_state_script = shared.script
    yield fake
    fake.close()


@pytest.fixture(params=['sync', 'async'])
def stand(request: pytest.FixtureRequest, server: FakeYnisonServer, api: FakeApi) -> Iterator[Stand]:
    result = Stand(str(request.param), server, api)
    result.driver.start()
    wait_until(lambda: result.driver.client.playback_state.current_item is not None)
    yield result
    result.close()


@pytest.fixture
def fast_retry(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(PlayReporter, '_INTERVAL', 0.02)
    monkeypatch.setattr(PlayReporterAsync, '_INTERVAL', 0.02)


@pytest.fixture
def cycles(monkeypatch: pytest.MonkeyPatch) -> List[float]:
    """Ожидания цикла отправки. Сам по себе, без события, цикл в тесте не просыпается."""
    result: List[float] = []
    get_wait = PlayReporterBase._get_wait

    def record(reporter: PlayReporterBase) -> float:
        delay = get_wait(reporter)
        result.append(delay)

        return delay

    monkeypatch.setattr(PlayReporterBase, '_INTERVAL', BLOCK_TIMEOUT)
    monkeypatch.setattr(PlayReporterBase, '_get_wait', record)

    return result


def _make_queue(source: Source) -> Queue:
    items = [QueueItem(str(number), '500', duration_ms=180_000) for number in range(1, 4)]

    return Queue.from_items(items, source=source)


def _make_wave_queue() -> Queue:
    source = Source.wave(['fake:seed'])
    items = [QueueItem('1', '500', batch_id='batch-1', duration_ms=180_000), QueueItem('2', '500', batch_id='batch-1')]

    return Queue.from_items(items, source=source, wave=WaveSession('fake-session', source.seeds))


def _wait_cycle(cycles: List[float], count: int) -> None:
    wait_until(lambda: len(cycles) > count)


def _count_loads(stand: Stand) -> int:
    return sum(1 for call in stand.handler.calls if call[0] == 'load')


def _play(stand: Stand, queue: Queue) -> None:
    count = _count_loads(stand)
    stand.driver.call('play_queue', queue)
    wait_until(lambda: stand.driver.client.playback_state.queue.source == queue.source)
    wait_until(lambda: _count_loads(stand) > count)
    wait_until(lambda: stand.driver.client._session._loading is None)


class TestPlayReporter:
    def test_disabled_reporter_is_silent(self, stand: Stand) -> None:
        _play(stand, _make_queue(Source.album('500')))
        stand.driver.call('next_track')

        assert not stand.reporter.is_running
        assert stand.api.calls == []

    def test_start_and_end(self, stand: Stand) -> None:
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)
        stand.driver.call('next_track')
        stand.wait_plays(3)

        assert stand.reporter.is_running
        assert [(play['trackId'], play.get('changeReason')) for play in stand.plays] == [
            ('1', None),
            ('1', 'skip'),
            ('2', None),
        ]
        assert stand.plays[0]['playId'] == stand.plays[1]['playId'] != stand.plays[2]['playId']
        assert (stand.plays[0]['from'], stand.plays[0]['context']) == ('python-sdk', 'album')

    def test_stop_ends_play(self, stand: Stand) -> None:
        _play(stand, _make_queue(Source.album('500')))
        stand.set_running(is_running=True)
        stand.set_running(is_running=True)
        stand.wait_plays(1)

        stand.set_running(is_running=False)
        count = len(stand.api.calls)
        stand.driver.call('next_track')

        assert not stand.reporter.is_running
        assert [play.get('changeReason') for play in stand.plays] == [None, 'in_progress']
        assert len(stand.api.calls) == count

    def test_restart(self, stand: Stand) -> None:
        _play(stand, _make_queue(Source.album('500')))
        for count in (1, 3):
            stand.set_running(is_running=True)
            stand.wait_plays(count)
            stand.set_running(is_running=False)

        assert len({str(play['playId']) for play in stand.plays}) == 2

    def test_wave_feedback(self, stand: Stand) -> None:
        stand.set_running(is_running=True)
        _play(stand, _make_wave_queue())
        stand.wait_plays(1)
        stand.driver.call('next_track')
        wait_until(lambda: len(stand.api.get_calls(FEEDBACK_PATH)) >= 4)

        events = [call.body['event'] for call in stand.api.get_calls(FEEDBACK_PATH)]
        assert [event['type'] for event in events if isinstance(event, dict)] == [
            'radioStarted',
            'trackStarted',
            'skip',
            'trackStarted',
        ]

    def test_transfer_ends_play(self, stand: Stand) -> None:
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)
        stand.driver.call('transfer_to', PLAYER_DEVICE_ID)
        stand.wait_plays(2)

        assert stand.plays[1]['changeReason'] == 'in_progress'

    @pytest.mark.parametrize('is_remembered', [True, False])
    def test_progress_is_saved_for_podcasts(self, stand: Stand, is_remembered: bool) -> None:
        stand.api.reply('/tracks', [make_track('1', remember_position=is_remembered)])
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)
        stand.driver.call('report_paused', 90_000)
        wait_until(lambda: len(stand.api.get_calls('/tracks')) == 1)
        stand.set_running(is_running=False)

        calls = stand.api.get_calls(PROGRESS_PATH)
        assert (len(calls) > 0) == is_remembered
        assert len(stand.api.get_calls('/tracks')) == 1
        if is_remembered:
            assert (calls[0].params['trackId'], calls[0].params['positionSec']) == ('1', 90)
            assert (calls[0].params['trackLengthSec'], calls[0].params['finished']) == (180, 'false')

    @pytest.mark.usefixtures('fast_retry')
    def test_network_error_is_retried(self, stand: Stand) -> None:
        stand.api.reply('/plays', NetworkError('fake'), NetworkError('fake'), 'ok')
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(3)

        assert len({str(play['playId']) for play in stand.plays}) == 1
        assert stand.reporter.is_running

    @pytest.mark.usefixtures('fast_retry')
    def test_broken_network_does_not_stop_player(self, stand: Stand) -> None:
        stand.api.reply('/plays', NetworkError('fake'))
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(6)
        stand.driver.call('next_track')

        current = stand.driver.client.playback_state.current_item
        assert current is not None
        assert current.id == '2'
        assert stand.reporter.is_running

    def test_repeat_with_slow_load(self, stand: Stand, clock: FakeClock) -> None:
        stand.set_running(is_running=True)
        _play(stand, replace(_make_queue(Source.album('500')), repeat_mode=RepeatMode.ONE))
        stand.wait_plays(1)
        stand.driver.call('report_progress', 179_500, 180_000)
        stand.poll()
        count = _count_loads(stand)
        stand.handler.can_load.clear()
        stand.driver.call('report_finished')
        wait_until(lambda: _count_loads(stand) > count)
        clock.advance(1.2)
        stand.poll()
        clock.advance(0.3)
        stand.handler.can_load.set()
        wait_until(lambda: stand.driver.client._session._loading is None)
        clock.advance(0.3)
        stand.poll()
        stand.set_running(is_running=False)

        assert [(play['trackId'], play.get('changeReason')) for play in stand.plays] == [
            ('1', None),
            ('1', 'finish'),
            ('1', None),
            ('1', 'in_progress'),
        ]
        assert [play['isRepeated'] for play in stand.plays] == [False, True, False, False]
        assert stand.plays[1]['playId'] != stand.plays[2]['playId']

    @pytest.mark.parametrize('repeat_mode', [RepeatMode.ONE, RepeatMode.NONE])
    def test_finish_before_poll(self, stand: Stand, repeat_mode: RepeatMode) -> None:
        stand.set_running(is_running=True)
        _play(stand, replace(_make_queue(Source.album('500')), repeat_mode=repeat_mode))
        stand.wait_plays(1)
        stand.driver.call('report_progress', 170_000, 180_000)
        stand.driver.call('report_finished')
        stand.wait_plays(3)

        next_id = '1' if repeat_mode is RepeatMode.ONE else '2'
        assert [(play['trackId'], play.get('changeReason')) for play in stand.plays] == [
            ('1', None),
            ('1', 'finish'),
            (next_id, None),
        ]
        assert stand.plays[1]['isRepeated'] == (repeat_mode is RepeatMode.ONE)

    def test_early_end_of_wave_track_is_not_skip(self, stand: Stand) -> None:
        stand.set_running(is_running=True)
        _play(stand, _make_wave_queue())
        stand.wait_plays(1)
        stand.driver.call('report_progress', 170_000, 180_000)
        stand.driver.call('report_finished')
        wait_until(lambda: len(stand.api.get_calls(FEEDBACK_PATH)) >= 4)

        events = [call.body['event'] for call in stand.api.get_calls(FEEDBACK_PATH)]
        assert [event['type'] for event in events if isinstance(event, dict)] == [
            'radioStarted',
            'trackStarted',
            'trackFinished',
            'trackStarted',
        ]

    def test_buffering_is_not_played_time(self, stand: Stand, clock: FakeClock) -> None:
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)
        clock.advance(1)
        stand.driver.call('report_progress', 100, 180_000)
        stand.driver.call('next_track')
        stand.wait_plays(3)

        total = stand.plays[1]['totalPlayedSeconds']
        assert isinstance(total, float)
        assert total < 0.8
        assert stand.plays[1]['seek'] is False

    @pytest.mark.parametrize('method', ['finish', 'measure'])
    def test_reporter_error_does_not_break_player(
        self, stand: Stand, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, method: str
    ) -> None:
        def fail(*_args: object) -> None:
            raise ValueError('secret')

        monkeypatch.setattr(PlayTracker, method, fail)
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)
        stand.driver.call('report_progress', 170_000, 180_000)
        stand.driver.call('report_finished')
        stand.wait_plays(3)

        current = stand.driver.client.playback_state.current_item
        assert current is not None
        assert current.id == '2'
        assert 'ValueError' in caplog.text
        assert 'secret' not in caplog.text

    def test_slow_delivery_does_not_block_player(self, stand: Stand, monkeypatch: pytest.MonkeyPatch) -> None:
        started = threading.Event()
        released = threading.Event()
        delivered: List[bool] = []

        def deliver(_reporter: PlayReporter, _delivery: Delivery) -> None:
            started.set()
            delivered.append(released.wait(BLOCK_TIMEOUT))

        async def deliver_async(_reporter: PlayReporterAsync, _delivery: Delivery) -> None:
            started.set()
            loop = asyncio.get_running_loop()
            delivered.append(await loop.run_in_executor(None, released.wait, BLOCK_TIMEOUT))

        monkeypatch.setattr(PlayReporter, '_deliver', deliver)
        monkeypatch.setattr(PlayReporterAsync, '_deliver', deliver_async)
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        assert started.wait(5)

        stand.driver.call('report_progress', 170_000, 180_000)
        stand.driver.call('report_finished')
        count = len(delivered)
        released.set()

        assert count == 0

    def test_skip_near_end_is_not_finish(self, stand: Stand) -> None:
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)
        stand.driver.call('report_progress', 170_000, 180_000)
        stand.driver.call('next_track')
        stand.wait_plays(3)

        assert stand.plays[1]['changeReason'] == 'skip'

    def test_unexpected_error_drops_only_one_report(self, stand: Stand, caplog: pytest.LogCaptureFixture) -> None:
        stand.api.reply('/plays', ValueError('secret'), 'ok')
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)
        stand.driver.call('next_track')
        stand.wait_plays(3)

        assert [play['trackId'] for play in stand.plays] == ['1', '1', '2']
        assert 'ValueError' in caplog.text
        assert 'secret' not in caplog.text

        stand.set_running(is_running=False)
        assert not stand.reporter.is_running

    def test_playback_events_do_not_speed_up_retries(self, stand: Stand, cycles: List[float]) -> None:
        stand.api.reply('/plays', NetworkError('fake'))
        stand.set_running(is_running=True)
        _play(stand, _make_queue(Source.album('500')))
        stand.wait_plays(1)

        for number in range(10):
            count = len(cycles)
            stand.driver.call('report_paused' if number % 2 == 0 else 'report_playing')
            _wait_cycle(cycles, count)

        assert len(stand.plays) == 1

    @pytest.mark.parametrize('stand', ['async'], indirect=True)
    def test_cancelled_stop(self, stand: Stand, monkeypatch: pytest.MonkeyPatch) -> None:
        reporter = stand.reporter
        assert isinstance(reporter, PlayReporterAsync)
        deliveries: List[Delivery] = []

        async def deliver(delivery: Delivery) -> None:
            deliveries.append(delivery)
            await asyncio.sleep(60)

        async def cancel_stop() -> None:
            stopping = asyncio.ensure_future(_stop(reporter))
            await asyncio.sleep(0.1)
            _ = stopping.cancel()
            with pytest.raises(asyncio.CancelledError):
                await stopping

        with monkeypatch.context() as patch:
            patch.setattr(reporter, '_deliver', deliver)
            stand.set_running(is_running=True)
            _play(stand, _make_queue(Source.album('500')))
            wait_until(lambda: len(deliveries) > 0)
            asyncio.run_coroutine_threadsafe(cancel_stop(), stand._loop).result(10)

        assert not reporter.is_running

        stand.set_running(is_running=False)
        stand.set_running(is_running=True)
        stand.wait_plays(1)

        assert reporter.is_running

    @pytest.mark.parametrize('stand', ['sync'], indirect=True)
    def test_activation_during_start_is_not_missed(
        self, stand: Stand, monkeypatch: pytest.MonkeyPatch, cycles: List[float]
    ) -> None:
        start_thread = threading.Thread.start

        def start_and_play(thread: threading.Thread) -> None:
            start_thread(thread)
            if thread.name == 'ynison-reports':
                _wait_cycle(cycles, 0)
                _play(stand, _make_queue(Source.album('500')))
                time.sleep(0.2)

        monkeypatch.setattr(threading.Thread, 'start', start_and_play)
        stand.set_running(is_running=True)
        stand.wait_plays(1)

        assert len(stand.plays) == 1

    def test_context_manager(self, stand: Stand) -> None:
        reporter = stand.reporter
        states: List[bool] = []

        if isinstance(reporter, PlayReporter):
            with reporter:
                states.append(reporter.is_running)
        else:
            asyncio.run_coroutine_threadsafe(_use(reporter, states.append), stand._loop).result(10)

        assert states == [True]
        assert not reporter.is_running


async def _use(reporter: PlayReporterAsync, record: Callable[[bool], None]) -> None:
    async with reporter:
        record(reporter.is_running)


async def _stop(reporter: PlayReporterAsync) -> None:
    await reporter.stop()


async def _poll(reporter: PlayReporterAsync) -> None:
    reporter._poll()
