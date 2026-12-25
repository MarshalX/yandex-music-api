import asyncio

import pytest

pytest.importorskip('websockets')
pytest.importorskip('betterproto')

from yandex_music import ClientAsync
from yandex_music.ynison import PlayReporterAsync, YnisonPlayerAsync
from yandex_music.ynison._waiting import wait_for
from yandex_music.ynison.playback import DeviceProfile

from .ynison_fake_server import CLIENT_DEVICE_ID
from .ynison_session_harness import RecordingHandler


class TestWaitFor:
    def test_result(self) -> None:
        assert asyncio.run(wait_for(asyncio.sleep(0, 'fake'), 1)) == 'fake'

    def test_error(self) -> None:
        async def fail() -> None:
            raise ValueError('fake')

        with pytest.raises(ValueError, match='fake'):
            asyncio.run(wait_for(fail(), 1))

    def test_timeout_cancels_waiting(self) -> None:
        async def run() -> None:
            task = asyncio.ensure_future(asyncio.Event().wait())
            with pytest.raises(asyncio.TimeoutError):
                _ = await wait_for(task, 0.01)
            _ = await asyncio.wait({task}, timeout=1)

            assert task.cancelled()

        asyncio.run(run())

    def test_cancel_with_result_is_not_lost(self) -> None:
        async def run() -> None:
            event = asyncio.Event()
            task = asyncio.ensure_future(wait_for(event.wait(), 60))
            await asyncio.sleep(0.01)
            event.set()
            _ = task.cancel()
            _ = await asyncio.wait({task}, timeout=1)

            assert task.cancelled()

        asyncio.run(run())


class TestReporterCancel:
    def test_cancel_with_wake_up_is_not_lost(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(PlayReporterAsync, '_INTERVAL', 60)

        async def run() -> None:
            player = YnisonPlayerAsync('fake', RecordingHandler(), DeviceProfile('Test Player'), CLIENT_DEVICE_ID)
            reporter = PlayReporterAsync(ClientAsync(), player)
            await reporter.start()
            await asyncio.sleep(0.05)
            task = reporter._task
            assert task is not None

            reporter._wake_up()
            _ = task.cancel()
            _ = await asyncio.wait({task}, timeout=1)

            assert task.cancelled()

        asyncio.run(run())
