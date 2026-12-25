from typing import List, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison._core.commands import NextTrackCommand
from yandex_music.ynison.playback import PlaybackState

from .ynison_session_harness import SessionHarness


@pytest.fixture
def harness() -> SessionHarness:
    result = SessionHarness()
    result.become_active()

    return result


@pytest.fixture
def finished(harness: SessionHarness) -> List[Tuple[int, int]]:
    result: List[Tuple[int, int]] = []

    def record(state: PlaybackState) -> None:
        assert harness.session.state is state
        result.append((state.queue.current_index, state.status.position_ms))

    harness.events.finished.listeners.append(record)

    return result


class TestMeasuredEvent:
    def test_previous_and_new_position(self, harness: SessionHarness) -> None:
        positions: List[Tuple[int, int]] = []
        harness.events.measured.listeners.append(
            lambda states: positions.append((states[0].status.position_ms, states[1].status.position_ms))
        )
        _ = harness.run(harness.session.report_progress(50_000, 180_000))
        _ = harness.run(harness.session.report_progress(51_000, 180_000))

        assert positions == [(1000, 50_000), (50_000, 51_000)]

    def test_command_is_not_measured(self, harness: SessionHarness) -> None:
        states: List[Tuple[PlaybackState, PlaybackState]] = []
        harness.events.measured.listeners.append(states.append)
        _ = harness.run(harness.session.execute(NextTrackCommand()))
        _ = harness.run(harness.session.report_paused(paused=True))

        assert states == []


class TestFinishedEvent:
    def test_is_sent_before_next_track(self, harness: SessionHarness, finished: List[Tuple[int, int]]) -> None:
        _ = harness.run(harness.session.report_progress(50_000, 180_000))
        _ = harness.run(harness.session.report_finished())

        assert finished == [(0, 50_000)]
        assert harness.session.state.queue.current_index == 1

    def test_does_not_wait_for_calls(self, harness: SessionHarness, finished: List[Tuple[int, int]]) -> None:
        output = harness.session.report_finished()

        assert len(finished) == 1
        assert len(output.calls) > 0

    def test_skip_is_not_finish(self, harness: SessionHarness, finished: List[Tuple[int, int]]) -> None:
        _ = harness.run(harness.session.execute(NextTrackCommand()))

        assert finished == []

    def test_ignored_while_loading(self, harness: SessionHarness, finished: List[Tuple[int, int]]) -> None:
        harness.auto_finish = False
        _ = harness.run(harness.session.report_finished())
        _ = harness.run(harness.session.report_finished())

        assert len(finished) == 1

    def test_passive_device(self, finished: List[Tuple[int, int]]) -> None:
        passive = SessionHarness()
        _ = passive.connect()
        passive.events.finished.listeners.append(lambda _state: finished.append((0, 0)))
        _ = passive.run(passive.session.report_finished())

        assert finished == []

    def test_removed_listener(self, harness: SessionHarness) -> None:
        states: List[PlaybackState] = []
        harness.events.finished.listeners.append(states.append)
        harness.events.remove(states.append)
        _ = harness.run(harness.session.report_finished())

        assert states == []
