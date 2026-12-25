from dataclasses import replace
from typing import List, Optional

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import (
    YnisonConnectionClosedError,
    YnisonDeviceDisplacedError,
    YnisonError,
    YnisonServerError,
    YnisonUnauthorizedError,
)
from yandex_music.ynison._core.reconnect import ReconnectPolicy, is_rebalance_error, is_terminal_error
from yandex_music.ynison._core.versions import SentStatuses, VersionOrigin, VersionTracker
from yandex_music.ynison.playback import PlaybackStatus, StateVersion


def make_error(
    code: Optional[str] = None, go_away: Optional[int] = None, ladder: Optional[List[int]] = None
) -> YnisonServerError:
    return YnisonServerError(
        'fake', error_code=code, go_away_seconds=go_away, backoff_ms=ladder if ladder is not None else []
    )


class TestVersionTracker:
    def test_confirmed_and_stale(self) -> None:
        tracker = VersionTracker(1000)
        tracker.register(StateVersion('1'), 0)
        tracker.register(StateVersion('2'), 0)

        assert tracker.classify(StateVersion('1')) is VersionOrigin.STALE
        assert tracker.has_pending(0)
        assert tracker.classify(StateVersion('2')) is VersionOrigin.CONFIRMED
        assert not tracker.has_pending(0)

    def make_long_history(self, step_ms: int = 1) -> VersionTracker:
        tracker = VersionTracker(1000)
        for index in range(1000):
            tracker.register(StateVersion(f'own-{index}', 'fake-device', 5000 + index * step_ms), 0)

        return tracker

    @pytest.mark.parametrize('step_ms', [1, 0, -1])
    def test_forgotten_own_version_is_stale(self, step_ms: int) -> None:
        tracker = self.make_long_history(step_ms)

        for index in range(999):
            version = StateVersion(f'own-{index}', 'fake-device', 5000 + index * step_ms)
            assert tracker.classify(version) is VersionOrigin.STALE
        assert tracker.has_pending(0)

    @pytest.mark.parametrize(
        'version',
        [
            StateVersion('previous-run', 'fake-device', 4999),
            StateVersion('second-connection', 'fake-device', 6000),
            StateVersion('foreign', 'fake-other', 5100),
            StateVersion('no-device', '', 5100),
        ],
    )
    def test_foreign_after_long_history(self, version: StateVersion) -> None:
        assert self.make_long_history().classify(version) is VersionOrigin.NEW

    def test_foreign(self) -> None:
        tracker = VersionTracker(1000)

        assert tracker.classify(StateVersion('7')) is VersionOrigin.NEW
        assert tracker.classify(StateVersion('7')) is VersionOrigin.KNOWN
        assert tracker.classify(StateVersion()) is VersionOrigin.UNVERSIONED

    def test_pending_expires(self) -> None:
        tracker = VersionTracker(1000)
        tracker.register(StateVersion('1'), 0)

        assert tracker.has_pending(999)
        assert not tracker.has_pending(1000)

    def test_cancelled_edit_applied_by_server_is_foreign(self) -> None:
        tracker = VersionTracker(1000)
        tracker.register(StateVersion('1'), 0)
        tracker.cancel()

        assert tracker.classify(StateVersion('1')) is VersionOrigin.NEW
        assert tracker.classify(StateVersion('1')) is VersionOrigin.CONFIRMED


class TestSentStatuses:
    def test_echo(self) -> None:
        sent = PlaybackStatus(position_ms=100, duration_ms=200, paused=True, timestamp_ms=0)
        newer = replace(sent, position_ms=150, timestamp_ms=5)
        statuses = SentStatuses()
        statuses.add(sent)
        statuses.add(newer)

        assert statuses.is_echo(replace(sent, position_ms=101), 1000)
        assert not statuses.is_echo(sent, 60_000)
        assert statuses.is_echo(newer, 60_000)
        assert not statuses.is_echo(replace(newer, paused=False), 1000)


class TestReconnectPolicy:
    def test_ladder(self) -> None:
        policy = ReconnectPolicy([0, 1000, 5000])

        assert [policy.next_delay(0) for _ in range(4)] == [0, 1, 5, 5]

        policy.mark_healthy()

        assert policy.next_delay(250) == 0.25

    def test_server_ladder(self) -> None:
        policy = ReconnectPolicy([0])
        policy.remember_error(make_error(ladder=[100, 200]))

        assert [policy.next_delay(0) for _ in range(3)] == [0.1, 0.2, 0.2]

    def test_go_away_is_exact_and_used_once(self) -> None:
        policy = ReconnectPolicy([0, 1000])
        policy.remember_error(make_error(go_away=7))

        assert policy.next_delay(250) == 7
        assert policy.next_delay(0) == 1

    def test_rare_rebalance_is_not_a_failure(self) -> None:
        now = [0.0]
        policy = ReconnectPolicy([0], max_attempts=0, clock=lambda: now[0])
        policy.mark_healthy()
        policy.remember_error(make_error(code='300100001'))
        assert policy.next_delay(100) == 0.1

        policy.mark_healthy()
        now[0] = 61.0
        policy.remember_error(make_error(code='300100001'))
        assert policy.next_delay(100) == 0.1

    def test_rebalance_without_state_is_a_failure(self) -> None:
        policy = ReconnectPolicy([0], max_attempts=2, clock=lambda: 0.0)

        for error in (make_error(code='300100001'), YnisonConnectionClosedError('fake')):
            policy.remember_error(error)
            _ = policy.next_delay(0)
        policy.remember_error(make_error(code='300100001'))

        with pytest.raises(YnisonServerError):
            _ = policy.next_delay(0)

    def test_delay_grows_until_connection_is_stable(self) -> None:
        now = [0.0]
        policy = ReconnectPolicy([0, 1000, 5000], max_attempts=1, clock=lambda: now[0])

        def drop_after(seconds: float) -> float:
            policy.mark_healthy()
            now[0] += seconds
            policy.remember_error(YnisonConnectionClosedError('fake'))
            return policy.next_delay(0)

        assert [drop_after(1) for _ in range(4)] == [0, 1, 5, 5]
        assert drop_after(60) == 0
        assert [drop_after(1) for _ in range(2)] == [0, 1]

    def test_series_of_rebalances_is_limited(self) -> None:
        policy = ReconnectPolicy([0, 1000], max_attempts=2, clock=lambda: 0.0)
        error = make_error(code='300100001')
        delays: List[float] = []

        for _ in range(3):
            policy.mark_healthy()
            policy.remember_error(error)
            delays.append(policy.next_delay(0))
        policy.mark_healthy()
        policy.remember_error(error)

        assert delays == [0, 1, 1]
        with pytest.raises(YnisonServerError):
            _ = policy.next_delay(0)

    def test_attempts_are_limited(self) -> None:
        error = YnisonConnectionClosedError('fake')
        policy = ReconnectPolicy([0], max_attempts=1)
        policy.remember_error(error)
        _ = policy.next_delay(0)

        with pytest.raises(YnisonConnectionClosedError) as caught:
            _ = policy.next_delay(0)
        assert caught.value is error

    @pytest.mark.parametrize(
        ('error', 'is_terminal', 'is_rebalance'),
        [
            (YnisonUnauthorizedError('fake'), True, False),
            (YnisonDeviceDisplacedError('fake'), True, False),
            (make_error(go_away=5), True, False),
            (make_error('300100001'), False, True),
            (make_error('300100002'), False, True),
            (make_error('400030002'), False, False),
            (YnisonConnectionClosedError('fake'), False, False),
        ],
    )
    def test_classification(self, error: YnisonError, is_terminal: bool, is_rebalance: bool) -> None:
        assert is_terminal_error(error) is is_terminal
        assert is_rebalance_error(error) is is_rebalance
