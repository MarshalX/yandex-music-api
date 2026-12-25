"""Синхронный репортёр прослушиваний."""

import threading
from types import TracebackType
from typing import Optional, Type

from typing_extensions import Self, override

from yandex_music import Client
from yandex_music.ynison._reports.delivery import Delivery
from yandex_music.ynison._reports.feedback_delivery import FeedbackDelivery
from yandex_music.ynison._reports.outbox import logger
from yandex_music.ynison._reports.play_delivery import PlayDelivery
from yandex_music.ynison._reports.progress_delivery import ProgressDelivery
from yandex_music.ynison._reports.reporter_base import PlayReporterBase
from yandex_music.ynison.playback import PlaybackDevice, PlaybackState
from yandex_music.ynison.player import YnisonPlayer


class PlayReporter(PlayReporterBase):
    """Синхронный репортёр: сообщает Яндекс Музыке, что слушает пользователь плеера.

    Отправляет начало и конец каждого прослушивания, обратную связь волны и позицию в подкастах и книгах.
    Учитываются только треки каталога и только пока звук играет это устройство.

    Warning:
        По умолчанию ничего не отправляется: репортёр нужно создать и включить. Отчёты меняют историю
        прослушиваний и рекомендации аккаунта.

    Note:
        Прослушанное время это реальное время звучания без пауз, перемотки и буферизации, на двойной скорости
        оно вдвое меньше пройденной части трека. Считается оно по позиции плеера. Чтобы оно было точным, вызывайте
        :meth:`yandex_music.ynison.YnisonPlayer.report_progress` с длительностью трека, а о конце трека
        сообщайте через :meth:`yandex_music.ynison.YnisonPlayer.report_finished`: переход к следующему треку без
        этого вызова считается пропуском, если до конца осталось больше двух секунд.

        После ошибки сети отчёт отправляется повторно в течение примерно пяти минут, на работу плеера ошибки
        не влияют. Неотправленные отчёты хранятся только в памяти, не больше ста: самые старые вытесняются.

    Пример:
        >>> with PlayReporter(client, player):
        ...     player.connect()
    """

    def __init__(self, client: Client, player: YnisonPlayer, from_: str = 'python-sdk') -> None:
        """Создаёт выключенный репортёр.

        Args:
            client: Клиент Yandex Music того же аккаунта, что и плеер.
            player: Плеер.
            from_: Место запуска для отчётов, если в очереди оно не указано.
        """
        super().__init__(from_)
        self._client = client
        self._player = player
        self._thread: Optional[threading.Thread] = None
        self._wake = threading.Event()
        self._is_stopping = False

    @property
    def is_running(self) -> bool:
        """Включён ли репортёр."""
        return self._thread is not None

    def start(self) -> None:
        """Включает отправку отчётов. Повторный вызов ничего не делает."""
        if self._thread is not None:
            return

        self._reset()
        self._wake.clear()
        self._is_stopping = False
        self._thread = threading.Thread(target=self._run, name='ynison-reports', daemon=True)
        _ = self._player.on_playback(self._on_playback)
        _ = self._player.on_active_device(self._on_active_device)
        self._watch(self._player._events)  # noqa: SLF001
        self._thread.start()

    def stop(self) -> None:
        """Выключает отправку отчётов. Текущее прослушивание заканчивается, накопленные отчёты отправляются."""
        thread = self._thread
        if thread is None:
            return

        self._player.remove_listener(self._on_playback)
        self._player.remove_listener(self._on_active_device)
        self._player.remove_listener(self._on_finished)
        self._player.remove_listener(self._on_measured)
        self._is_stopping = True
        self._wake.set()

        thread.join()
        self._thread = None
        self._report_undelivered()

    def __enter__(self) -> Self:
        """Включает репортёр.

        Returns:
            :obj:`yandex_music.ynison.PlayReporter`: Этот репортёр.
        """
        self.start()

        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        """Выключает репортёр."""
        self.stop()

    def _on_playback(self, state: PlaybackState) -> None:
        self._observe_event(state, self._player.is_active)
        self._wake.set()

    def _on_active_device(self, _device: Optional[PlaybackDevice]) -> None:
        if not self._player.is_active:
            self._interrupt()

        self._wake.set()

    @override
    def _wake_up(self) -> None:
        self._wake.set()

    def _run(self) -> None:
        while not self._is_stopping:
            self._poll()
            if self._get_retry_delay() == 0:
                self._deliver_all()
            self._wait()
            self._wake.clear()

        self._poll()
        self._interrupt()
        self._deliver_all()

    def _poll(self) -> None:
        self._poll_state(self._player.playback_state, self._player.is_active)

    def _wait(self) -> None:
        _ = self._wake.wait(self._get_wait())

    def _deliver_all(self) -> None:
        delivery = self._peek()
        while delivery is not None:
            if not self._try_deliver(delivery):
                return
            delivery = self._peek()

    def _try_deliver(self, delivery: Delivery) -> bool:
        try:
            self._deliver(delivery)
        except Exception as e:  # noqa: BLE001
            return self._fail(delivery, e)

        self._complete(delivery)

        return True

    def _deliver(self, delivery: Delivery) -> None:
        if isinstance(delivery, PlayDelivery):
            is_accepted = self._client.plays(delivery.play)
        elif isinstance(delivery, FeedbackDelivery):
            is_accepted = self._client.rotor_session_feedback(
                delivery.session_id, delivery.event, delivery.batch_id, delivery.from_
            )
        else:
            is_accepted = self._save_progress(delivery)

        if not is_accepted:
            logger.warning('Ynison: сервер не принял отчёт о прослушивании')

    def _save_progress(self, delivery: ProgressDelivery) -> bool:
        is_remembered = self._remembered.get(delivery.track_id)
        if is_remembered is None:
            is_remembered = self._remember_track(delivery.track_id, self._client.tracks([delivery.track_id]))
        if not is_remembered:
            return True

        return self._client.streams_progress_save_current(
            delivery.track_id,
            delivery.position_sec,
            delivery.duration_sec,
            finished=delivery.is_finished,
            timestamp=delivery.timestamp,
        )
