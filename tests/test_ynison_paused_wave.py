"""Пауза, перемотка и продолжение, пока доигравшая волна ждёт новых треков."""

from typing import List

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison._core.commands import PauseCommand, PlayCommand, PlayQueueCommand, SeekCommand
from yandex_music.ynison.playback import Queue, QueueItem, Source, WaveSession

from .ynison_session_harness import SessionHarness, foreign_version, own_state

NEXT = (QueueItem('next', duration_ms=180_000),)


def get_loads(harness: SessionHarness) -> List[object]:
    return [call[1] for call in harness.calls if call[0] == 'load']


@pytest.fixture
def harness() -> SessionHarness:
    harness = SessionHarness(has_queue_provider=True)
    harness.become_active()

    return harness


@pytest.fixture
def requested(harness: SessionHarness) -> Queue:
    source = Source.wave(['fake:seed'])
    wave = Queue.from_items(
        [QueueItem('w0', duration_ms=180_000)], source=source, wave=WaveSession('fake', source.seeds)
    )
    output = harness.run(harness.session.execute(PlayQueueCommand(wave)))
    assert output.extend is not None
    harness.now_ms += 180_000
    _ = harness.run(harness.session.report_finished())
    harness.calls.clear()

    return output.extend


def receive_foreign(harness: SessionHarness, paused: bool, position_ms: int, version: int) -> None:
    status = harness.session.state.status
    frame = own_state()
    frame.player_state = harness.echo().player_state
    frame.player_state.status.paused = paused
    frame.player_state.status.progress_ms = position_ms
    frame.player_state.status.duration_ms = status.duration_ms
    frame.player_state.status.version = foreign_version(version, harness.now_ms)
    _ = harness.receive(frame)


@pytest.mark.parametrize('is_foreign', [False, True])
@pytest.mark.parametrize('is_starved', [False, True])
def test_pause_keeps_wave_stopped(
    harness: SessionHarness, requested: Queue, is_foreign: bool, is_starved: bool
) -> None:
    if is_starved:
        _ = harness.run(harness.session.fail_extension(requested))
    if is_foreign and not is_starved:
        receive_foreign(harness, paused=True, position_ms=180_000, version=77)
    else:
        _ = harness.run(harness.session.execute(PauseCommand()))
    _ = harness.run(harness.session.extend_queue(requested, NEXT))

    assert harness.session.state.status.paused
    assert get_loads(harness) == []

    harness.now_ms += 1000
    if is_foreign:
        receive_foreign(harness, paused=False, position_ms=180_000, version=78)
    else:
        _ = harness.run(harness.session.execute(PlayCommand()))

    assert not harness.session.state.status.paused
    assert get_loads(harness) == ['next']


def test_play_waits_for_tracks_again(harness: SessionHarness, requested: Queue) -> None:
    _ = harness.run(harness.session.execute(PauseCommand()))
    _ = harness.run(harness.session.fail_extension(requested))
    output = harness.run(harness.session.execute(PlayCommand()))

    assert output.extend is not None
    assert not harness.session.state.status.paused
    assert not harness.last.update_playing_status.playing_status.paused
    assert get_loads(harness) == []

    _ = harness.run(harness.session.extend_queue(output.extend, NEXT))

    assert get_loads(harness) == ['next']


def test_pause_on_device(harness: SessionHarness, requested: Queue) -> None:
    _ = harness.run(harness.session.report_paused(True))
    _ = harness.run(harness.session.extend_queue(requested, NEXT))
    assert get_loads(harness) == []

    _ = harness.run(harness.session.report_paused(False))

    assert get_loads(harness) == ['next']


@pytest.mark.parametrize('is_foreign', [False, True])
def test_seek_cancels_next_track(harness: SessionHarness, requested: Queue, is_foreign: bool) -> None:
    if is_foreign:
        receive_foreign(harness, paused=False, position_ms=5000, version=77)
    else:
        _ = harness.run(harness.session.execute(SeekCommand(5000)))
    _ = harness.run(harness.session.extend_queue(requested, NEXT))

    current = harness.session.state.current_item
    assert current is not None
    assert current.id == 'w0'
    assert get_loads(harness) == []

    _ = harness.run(harness.session.report_finished())

    assert get_loads(harness) == ['next']


def test_seek_after_pause(harness: SessionHarness, requested: Queue) -> None:
    _ = harness.run(harness.session.execute(PauseCommand()))
    _ = harness.run(harness.session.execute(SeekCommand(5000)))
    _ = harness.run(harness.session.extend_queue(requested, NEXT))
    _ = harness.run(harness.session.execute(PlayCommand()))

    assert get_loads(harness) == []
    assert harness.calls[-1] == ('play',)
