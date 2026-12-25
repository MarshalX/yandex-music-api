from typing import TYPE_CHECKING, Iterator, List

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison.playback import ConnectionState, QueueItem

from .ynison_drivers import Driver, make_remote_driver
from .ynison_fake_server import (
    FakeYnisonServer,
    SharedState,
    make_playing_status,
    make_queue,
    make_state,
    wait_until,
)

if TYPE_CHECKING:
    from yandex_music.exceptions import YnisonError


@pytest.fixture(params=[True, False], ids=['status_version', 'no_status_version'])
def shared(request: pytest.FixtureRequest) -> SharedState:
    result = SharedState(make_state(queue=make_queue(5), status=make_playing_status(paused=False)))
    result.keeps_status_version = request.param is True

    return result


@pytest.fixture
def server(shared: SharedState) -> Iterator[FakeYnisonServer]:
    fake = FakeYnisonServer()
    fake.default_state_script = shared.script
    yield fake
    fake.close()


@pytest.fixture(params=['sync', 'async'])
def remote(request: pytest.FixtureRequest, server: FakeYnisonServer) -> Iterator[Driver]:
    driver = make_remote_driver(str(request.param), server)
    driver.start()
    wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
    yield driver
    driver.close()


class Series:
    """Выполняет команды, придерживая ответы сервера, и отдаёт их потом все сразу."""

    def __init__(self, remote: Driver, shared: SharedState, server: FakeYnisonServer) -> None:
        self.errors: List[YnisonError] = []
        self._remote = remote
        self._shared = shared
        self._server = server
        self._frames: List[str] = []
        self._shared.is_muted = True
        _ = remote.client.on_error(self.errors.append)

    def call(self, name: str, *args: object) -> None:
        count = len(self._server.received)
        self._remote.call(name, *args)
        self._server.wait_for(lambda: len(self._server.received) == count + 1)
        self._frames.append(self._shared.state.to_json())

    def deliver_first(self) -> None:
        received: List[object] = []
        _ = self._remote.client.on_state(received.append)
        self._server.push(self._frames[0])
        wait_until(lambda: len(received) == 1)

    def deliver(self) -> None:
        for frame in self._frames:
            self._server.push(frame)
        wait_until(lambda: not self._remote.client._session.has_pending_edits())


@pytest.fixture
def series(remote: Driver, shared: SharedState, server: FakeYnisonServer) -> Series:
    return Series(remote, shared, server)


class TestCommandsBeforeEcho:
    def test_next_and_previous(self, series: Series, remote: Driver, shared: SharedState) -> None:
        series.call('next_track')
        series.call('next_track')
        assert shared.state.player_state.player_queue.current_playable_index == 2

        series.call('previous_track')
        series.deliver()

        assert shared.state.player_state.player_queue.current_playable_index == 1
        assert remote.client.playback_state.queue.current_index == 1
        assert series.errors == []

    def test_first_track_and_back(self, series: Series, shared: SharedState) -> None:
        series.call('next_track')
        series.call('previous_track')

        assert shared.state.player_state.player_queue.current_playable_index == 0

    def test_late_echo_of_pause(self, series: Series, remote: Driver) -> None:
        series.call('pause')
        series.call('play')
        series.deliver_first()

        assert not remote.client.playback_state.status.paused

    def test_different_commands(self, series: Series, remote: Driver, shared: SharedState) -> None:
        series.call('pause')
        series.call('play')
        series.call('set_speed', 1.5)
        series.call('next_track')
        series.call('add_tracks', [QueueItem(id='new')])
        series.deliver()
        state = remote.client.playback_state

        assert series.errors == []
        assert (state.queue.current_index, len(state.queue.items), state.status.paused) == (1, 6, False)
        assert len(shared.state.player_state.player_queue.playable_list) == 6
