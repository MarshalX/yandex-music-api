"""Асинхронный репортёр прослушиваний."""

import asyncio
from contextlib import suppress
from types import TracebackType
from typing import Optional, Type

from typing_extensions import Self, override

from yandex_music import ClientAsync
from yandex_music.ynison._reports.delivery import Delivery
from yandex_music.ynison._reports.feedback_delivery import FeedbackDelivery
from yandex_music.ynison._reports.outbox import logger
from yandex_music.ynison._reports.play_delivery import PlayDelivery
from yandex_music.ynison._reports.progress_delivery import ProgressDelivery
from yandex_music.ynison._reports.reporter_base import PlayReporterBase
from yandex_music.ynison._waiting import wait_for
from yandex_music.ynison.playback import PlaybackDevice, PlaybackState
from yandex_music.ynison.player_async import YnisonPlayerAsync


class PlayReporterAsync(PlayReporterBase):
    """Асинхронный репортёр: сообщает Яндекс Музыке, что слушает пользователь плеера.

    Отправляет начало и конец каждого прослушивания, обратную связь волны и позицию в подкастах и книгах.
    Учитываются только треки каталога и только пока звук играет это устройство.

    Warning:
        По умолчанию ничего не отправляется: репортёр нужно создать и включить. Отчёты меняют историю
        прослушиваний и рекомендации аккаунта.

    Note:
        Прослушанное время это реальное время звучания без пауз, перемотки и буферизации, на двойной скорости
        оно вдвое меньше пройденной части трека. Считается оно по позиции плеера. Чтобы оно было точным, вызывайте
        :meth:`yandex_music.ynison.YnisonPlayerAsync.report_progress` с длительностью трека, а о конце трека
        сообщайте через :meth:`yandex_music.ynison.YnisonPlayerAsync.report_finished`: переход к следующему треку без
        этого вызова считается пропуском, если до конца осталось больше двух секунд.

        После ошибки сети отчёт отправляется повторно в течение примерно пяти минут, на работу плеера ошибки
        не влияют. Неотправленные отчёты хранятся только в памяти, не больше ста: самые старые вытесняются.

    Пример:
        >>> async with PlayReporterAsync(client, player):
        ...     await player.connect()
    """

    def __init__(self, client: ClientAsync, player: YnisonPlayerAsync, from_: str = 'python-sdk') -> None:
        """Создаёт выключенный репортёр.

        Args:
            client: Клиент Yandex Music того же аккаунта, что и плеер.
            player: Плеер.
            from_: Место запуска для отчётов, если в очереди оно не указано.
        """
        super().__init__(from_)
        self._client = client
        self._player = player
        self._task: Optional[asyncio.Task[None]] = None
        self._wake: Optional[asyncio.Event] = None
        self._is_stopping = False

    @property
    def is_running(self) -> bool:
        """Включён ли репортёр."""
        return self._task is not None

    async def start(self) -> None:
        """Включает отправку отчётов. Повторный вызов ничего не делает."""
        if self._task is not None:
            return

        self._reset()
        self._wake = asyncio.Event()
        self._is_stopping = False
        self._task = asyncio.ensure_future(self._run(self._wake))
        _ = self._player.on_playback(self._on_playback)
        _ = self._player.on_active_device(self._on_active_device)
        self._watch(self._player._events)  # noqa: SLF001

    async def stop(self) -> None:
        """Выключает отправку отчётов. Текущее прослушивание заканчивается, накопленные отчёты отправляются.

        Если вызов отменить, репортёр остановится сразу, а неотправленные отчёты будут потеряны.
        """
        task = self._task
        if task is None:
            return

        self._player.remove_listener(self._on_playback)
        self._player.remove_listener(self._on_active_device)
        self._player.remove_listener(self._on_finished)
        self._player.remove_listener(self._on_measured)
        self._is_stopping = True
        self._wake_up()

        try:
            await task
        finally:
            self._task = None
            self._report_undelivered()

    async def __aenter__(self) -> Self:
        """Включает репортёр.

        Returns:
            :obj:`yandex_music.ynison.PlayReporterAsync`: Этот репортёр.
        """
        await self.start()

        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        """Выключает репортёр."""
        await self.stop()

    def _on_playback(self, state: PlaybackState) -> None:
        self._observe_event(state, self._player.is_active)
        self._wake_up()

    def _on_active_device(self, _device: Optional[PlaybackDevice]) -> None:
        if not self._player.is_active:
            self._interrupt()

        self._wake_up()

    @override
    def _wake_up(self) -> None:
        if self._wake is not None:
            self._wake.set()

    async def _run(self, wake: asyncio.Event) -> None:
        while not self._is_stopping:
            self._poll()
            if self._get_retry_delay() == 0:
                await self._deliver_all()
            await self._wait(wake)
            wake.clear()

        self._poll()
        self._interrupt()
        await self._deliver_all()

    def _poll(self) -> None:
        self._poll_state(self._player.playback_state, self._player.is_active)

    async def _wait(self, wake: asyncio.Event) -> None:
        with suppress(asyncio.TimeoutError):
            _ = await wait_for(wake.wait(), self._get_wait())

    async def _deliver_all(self) -> None:
        delivery = self._peek()
        while delivery is not None:
            if not await self._try_deliver(delivery):
                return
            delivery = self._peek()

    async def _try_deliver(self, delivery: Delivery) -> bool:
        try:
            await self._deliver(delivery)
        except Exception as e:  # noqa: BLE001
            return self._fail(delivery, e)

        self._complete(delivery)

        return True

    async def _deliver(self, delivery: Delivery) -> None:
        if isinstance(delivery, PlayDelivery):
            is_accepted = await self._client.plays(delivery.play)
        elif isinstance(delivery, FeedbackDelivery):
            is_accepted = await self._client.rotor_session_feedback(
                delivery.session_id, delivery.event, delivery.batch_id, delivery.from_
            )
        else:
            is_accepted = await self._save_progress(delivery)

        if not is_accepted:
            logger.warning('Ynison: сервер не принял отчёт о прослушивании')

    async def _save_progress(self, delivery: ProgressDelivery) -> bool:
        is_remembered = self._remembered.get(delivery.track_id)
        if is_remembered is None:
            is_remembered = self._remember_track(delivery.track_id, await self._client.tracks([delivery.track_id]))
        if not is_remembered:
            return True

        return await self._client.streams_progress_save_current(
            delivery.track_id,
            delivery.position_sec,
            delivery.duration_sec,
            finished=delivery.is_finished,
            timestamp=delivery.timestamp,
        )
