"""Эхо собственного статуса: сервер возвращает его с отправленной версией или без неё."""

from dataclasses import replace
from typing import Iterator

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison._core.sync import StateSync, Verdict
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import ConnectionState, PlaybackStatus, StateVersion

from .ynison_backends import V1Backend, make_protocol_remote, make_shared_v1, make_shared_v2
from .ynison_drivers import Driver
from .ynison_fake_server import make_playing_status, wait_until
from .ynison_fake_server_v2 import FakeYnisonServerV2
from .ynison_session_harness import foreign_version

NOW_MS = 1_000_000
PLAYING = PlaybackStatus(position_ms=1000, duration_ms=90_000, paused=False, timestamp_ms=NOW_MS)
PAUSED = replace(PLAYING, paused=True, version=StateVersion('own-1', 'own', NOW_MS))
SOUGHT = replace(PLAYING, position_ms=50_000, version=StateVersion('own-1', 'own', NOW_MS))
FOREIGN = replace(PLAYING, position_ms=0, version=StateVersion('foreign-1', 'other', NOW_MS))


@pytest.fixture(params=[True, False], ids=['versioned', 'unversioned'])
def keeps_version(request: pytest.FixtureRequest) -> bool:
    return bool(request.param)


@pytest.fixture(params=[True, False], ids=['player', 'remote'])
def is_player(request: pytest.FixtureRequest) -> bool:
    return bool(request.param)


def make_echo(status: PlaybackStatus, keeps_version: bool) -> PlaybackStatus:
    return status if keeps_version else replace(status, version=StateVersion())


class TestStateSync:
    @pytest.mark.parametrize('own', [PAUSED, SOUGHT], ids=['pause', 'seek'])
    def test_cancelled_edit_applied_later_is_adopted_once(
        self, own: PlaybackStatus, keeps_version: bool, is_player: bool
    ) -> None:
        sync = StateSync(has_shared_version=False)
        sync.register_status(own, NOW_MS)
        echo = make_echo(own, keeps_version)

        assert sync.judge_status(own, FOREIGN, NOW_MS, is_player) is Verdict.CONFLICT
        assert sync.judge_status(FOREIGN, echo, NOW_MS, is_player) is Verdict.ADOPT
        assert sync.server_status == echo
        assert sync.judge_status(echo, echo, NOW_MS, is_player) is Verdict.IGNORE

    def test_echo_is_ignored(self, keeps_version: bool, is_player: bool) -> None:
        sync = StateSync(has_shared_version=False)
        sync.register_status(PAUSED, NOW_MS)
        echo = make_echo(PAUSED, keeps_version)

        assert sync.judge_status(PAUSED, echo, NOW_MS, is_player) is Verdict.IGNORE
        assert not sync.has_pending(NOW_MS)
        assert sync.judge_status(PAUSED, echo, NOW_MS + 1000, is_player) is Verdict.IGNORE

    @pytest.mark.parametrize('is_cancelled', [True, False])
    def test_old_echo_does_not_undo_fresh_edit(self, keeps_version: bool, is_player: bool, is_cancelled: bool) -> None:
        sync = StateSync(has_shared_version=False)
        progress = replace(PLAYING, version=StateVersion('own-0', 'own', NOW_MS))
        sync.register_status(progress, NOW_MS)
        if is_cancelled:
            _ = sync.judge_status(progress, FOREIGN, NOW_MS, is_player)
        sync.register_status(PAUSED, NOW_MS)

        assert sync.judge_status(PAUSED, make_echo(progress, keeps_version), NOW_MS, is_player) is Verdict.IGNORE
        assert sync.has_pending(NOW_MS)

    def test_old_echo_after_cancelled_edit_is_ignored(self, keeps_version: bool, is_player: bool) -> None:
        sync = StateSync(has_shared_version=False)
        progress = replace(PLAYING, version=StateVersion('own-0', 'own', NOW_MS))
        sync.register_status(progress, NOW_MS)
        sync.register_status(PAUSED, NOW_MS)
        _ = sync.judge_status(PAUSED, FOREIGN, NOW_MS, is_player)

        old = sync.judge_status(FOREIGN, make_echo(progress, keeps_version), NOW_MS, is_player)
        latest = sync.judge_status(FOREIGN, make_echo(PAUSED, keeps_version), NOW_MS, is_player)

        assert (old, latest) == (Verdict.IGNORE, Verdict.ADOPT)


class TestClient:
    @pytest.fixture
    def backend(self, keeps_version: bool) -> Iterator[V1Backend]:
        shared = make_shared_v1()
        shared.keeps_status_version = keeps_version
        server = FakeYnisonServerV2(make_shared_v2().script)
        server.default_state_script = shared.script
        yield V1Backend(server, shared)
        server.close()

    @pytest.fixture(params=['sync', 'async'])
    def remote(self, request: pytest.FixtureRequest, backend: V1Backend) -> Iterator[Driver]:
        driver = make_protocol_remote(str(request.param), backend._server, 'v1')
        driver.start()
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        yield driver
        driver.close()

    @pytest.mark.parametrize('action', ['pause', 'seek'])
    def test_foreign_next_meets_own_edit(self, remote: Driver, backend: V1Backend, action: str) -> None:
        shared = backend._shared
        shared.is_muted = True
        if action == 'seek':
            remote.call('seek', 50_000)
        else:
            remote.call('pause')
        wait_until(remote.client._session.has_pending_edits)
        wait_until(lambda: self.is_applied(shared.state.player_state.status, action))

        own = shared.state.player_state.status
        player_state = shared.state.player_state
        player_state.player_queue.current_playable_index += 1
        player_state.player_queue.version = foreign_version(77)
        player_state.status = make_playing_status(0, 90_000, paused=False)
        player_state.status.version = foreign_version(77)
        shared.push(backend._server)
        wait_until(
            lambda: remote.client.playback_state.queue.current_index == player_state.player_queue.current_playable_index
        )
        player_state.status = own
        shared.push(backend._server)

        expected = (action == 'pause', 50_000 if action == 'seek' else own.progress_ms)
        wait_until(lambda: self.get_status(remote) == expected)

    def is_applied(self, status: ynison_state.PlayingStatus, action: str) -> bool:
        return status.paused if action == 'pause' else status.progress_ms == 50_000

    def get_status(self, remote: Driver) -> object:
        status = remote.client.playback_state.status
        return status.paused, status.position_ms
