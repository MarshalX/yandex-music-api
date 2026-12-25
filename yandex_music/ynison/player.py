"""Синхронный плеер Ynison."""

import inspect
from typing import Optional

from yandex_music.utils.json_backend import JsonBackend
from yandex_music.utils.schema_mismatch import SchemaMismatchHandler
from yandex_music.ynison import messages
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison.client import YnisonClient
from yandex_music.ynison.playback import DeviceProfile, PlayerHandler, PlayerSettings, QueueItem, QueueProvider

_HANDLER_METHODS = ('load', 'play', 'pause', 'seek', 'stop', 'set_volume', 'set_speed')


class YnisonPlayer(YnisonClient):
    """Синхронный плеер Ynison: устройство, на котором можно слушать музыку из приложений Яндекса.

    Звук играет приложение через :class:`yandex_music.ynison.playback.PlayerHandler`. Библиотека вызывает
    его методы, когда воспроизведением управляют с другого устройства, хранит очередь, выбирает следующий
    трек и сообщает о состоянии серверу. При обрыве связи звук не прерывается, а изменения отправляются
    после переподключения.

    Плеер умеет всё, что и :class:`yandex_music.ynison.YnisonClient`: на активном устройстве команды
    выполняются сразу, на пассивном отправляются активному.

    Note:
        Методы плеера можно вызывать из любого потока, в том числе из методов обработчика.

    Пример:
        >>> player = YnisonPlayer(token, handler=MyHandler(), device=DeviceProfile(title='Кухня'))
        >>> player.connect()
    """

    def __init__(
        self,
        token: str,
        handler: PlayerHandler,
        device: DeviceProfile,
        device_id: Optional[str] = None,
        max_reconnect_attempts: Optional[int] = None,
        json_backend: Optional[JsonBackend] = None,
        queue_provider: Optional[QueueProvider] = None,
        settings: Optional[PlayerSettings] = None,
        protocol: ProtocolName = 'v1',
        report_unknown_fields: bool = False,
        on_schema_mismatch: Optional[SchemaMismatchHandler] = None,
    ) -> None:
        """Создаёт плеер. Подключение выполняется вызовом :meth:`connect` или через :meth:`session`.

        Args:
            token: OAuth-токен Yandex Music.
            handler: Управление звуком приложения.
            device: Описание устройства, которое увидят другие клиенты.
            device_id: Идентификатор устройства. По умолчанию детерминированный, вычисленный из токена.
                У двух плееров одного аккаунта он должен различаться.
            max_reconnect_attempts: Сколько подряд неудачных переподключений допускается,
                прежде чем :meth:`connect` завершится ошибкой. :obj:`None` означает без ограничения.
                Счётчик сбрасывает первое состояние от сервера, даже если соединение сразу оборвалось.
                Частоту таких подключений сдерживает пауза: она растёт, пока соединение не проработает 30 секунд.
            json_backend: JSON библиотека. По умолчанию используется глобальная,
                см. :func:`yandex_music.utils.json_backend.set_default_json_backend`.
            queue_provider: Источник треков для :meth:`start` и продолжения волны.
            settings: Настройки поведения.
            protocol: Версия протокола: `v1`, `v2` или `auto`. Вторая версия экспериментальная.
                `auto` начинает с неё и переходит на первую, если этого требует сервер, в том числе
                посреди сессии.
            report_unknown_fields: Сообщать о полях от сервера, которых нет в моделях, как у
                :class:`yandex_music.Client`. Значения в отчёт не попадают.
            on_schema_mismatch: Функция, которая получает отчёт
                :class:`yandex_music.utils.schema_mismatch.SchemaMismatch` вместо записи в лог.
                Вызывается один раз на модель и набор полей за процесс.
                Работает только вместе с `report_unknown_fields=True`.

        Raises:
            :class:`TypeError`: Если методы `handler` являются корутинами. Для них используйте
                :class:`yandex_music.ynison.YnisonPlayerAsync`.
            :class:`ValueError`: Если версия протокола неизвестна.
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если протокол не умеет заданный тип подключения.
        """
        if any(inspect.iscoroutinefunction(getattr(handler, name)) for name in _HANDLER_METHODS):
            raise TypeError('YnisonPlayer не поддерживает асинхронный handler; используйте YnisonPlayerAsync')

        super().__init__(
            token,
            device_id
            if device_id is not None and device_id != ''
            else messages.generate_device_id(seed=f'yandex-music-ynison-player:{token}'),
            device.title,
            max_reconnect_attempts,
            json_backend,
            queue_provider,
            protocol,
            report_unknown_fields,
            on_schema_mismatch,
        )
        self._become_player(device, handler, settings)

    @property
    def is_active(self) -> bool:
        """Играет ли звук это устройство. Сохраняется на время обрыва связи."""
        return self._session.is_active

    @property
    def volume(self) -> float:
        """Громкость этого устройства от `0.0` до `1.0`."""
        return self._session.volume

    def activate(self) -> None:
        """Забирает воспроизведение на это устройство.

        Когда сервер подтвердит переход, текущий трек будет загружен через
        :meth:`yandex_music.ynison.playback.PlayerHandler.load`.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._command(self._session.activate)

    def release(self) -> None:
        """Ставит воспроизведение на паузу и перестаёт быть активным устройством.

        Запуск очереди, для которого устройство ещё не стало активным, отменяется. Метод :meth:`start`,
        который в это время собирает очередь, завершится без ошибки и ничего не запустит,
        как только `queue_provider` вернёт результат.
        Запуск на другом активном устройстве не отменяется. В остальных случаях на пассивном устройстве
        и после :meth:`disconnect` ничего не делает.

        Метод :meth:`play_queue` или :meth:`start`, который в другом потоке ждёт восстановления связи, не отменяется.

        Если связь оборвалась раньше ответа сервера, активность отдаётся после переподключения.
        Если сервер не ответил за 5 секунд, устройство остаётся активным на паузе, `on_error` получает
        :class:`yandex_music.exceptions.YnisonTimeoutError`, а повторный вызов снова отправляет запрос.
        Срок проверяется при следующей команде или сообщении сервера, :meth:`report_progress` его не проверяет.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
                Воспроизведение и сборка очереди при этом продолжаются.
        """
        if self._session.is_active and not self._session.is_releasing and not self._stop.is_set():
            self._wait_ready(must_be_online=True)

        with self._session_lock:
            can_cancel = self._can_cancel_build()
            if not self._stop.is_set():
                self._send_release()
            if can_cancel:
                self._cancel_build()

    def _send_release(self) -> None:
        must_be_online = self._session.is_active and not self._session.is_releasing
        if must_be_online and not self._can_execute(must_be_online):
            raise self._interrupted_error()

        _ = self._perform(self._session.release, must_be_online)

    def report_progress(self, position_ms: int, duration_ms: int = 0) -> None:
        """Сообщает текущую позицию. Вызывайте примерно раз в секунду.

        На сервер уходят только позиции, которых он не ожидает. Во время обрыва связи не отправляется ничего.

        Args:
            position_ms: Позиция в миллисекундах.
            duration_ms: Длительность в миллисекундах. `0`, если неизвестна.
        """
        _ = self._perform(lambda: self._session.report_progress(position_ms, duration_ms))

    def report_paused(self, position_ms: Optional[int] = None) -> None:
        """Сообщает, что воспроизведение поставили на паузу на самом устройстве.

        Args:
            position_ms: Позиция в миллисекундах. По умолчанию вычисляется.
        """
        _ = self._perform(lambda: self._session.report_paused(paused=True, position_ms=position_ms))

    def report_playing(self, position_ms: Optional[int] = None) -> None:
        """Сообщает, что воспроизведение продолжили на самом устройстве.

        Args:
            position_ms: Позиция в миллисекундах. По умолчанию вычисляется.
        """
        _ = self._perform(lambda: self._session.report_paused(paused=False, position_ms=position_ms))

    def report_finished(self, item: Optional[QueueItem] = None) -> None:
        """Сообщает, что трек доиграл до конца.

        Следующий трек выбирается с учётом повтора, перемешивания и волны. В конце очереди
        воспроизведение встаёт на паузу.

        Args:
            item: Доигравший трек, полученный в :meth:`yandex_music.ynison.playback.PlayerHandler.load`. Если играет
                уже другой трек, вызов ничего не делает. Без него доигравшим считается текущий трек.
        """
        _ = self._perform(lambda: self._session.report_finished(item))

    def report_volume(self, volume: float) -> None:
        """Сообщает, что громкость изменили на самом устройстве.

        Args:
            volume: Громкость от `0.0` до `1.0`.
        """
        _ = self._perform(lambda: self._session.report_volume(volume))

    def report_track_info(self, item: QueueItem, title: str, cover_url: Optional[str] = None) -> None:
        """Сообщает название и обложку трека, если в очереди их не было.

        Их увидят пульты. Уже известные название и обложка не меняются, а если играет уже другой трек,
        вызов ничего не делает.

        Args:
            item: Трек, полученный в :meth:`yandex_music.ynison.playback.PlayerHandler.load`.
            title: Название.
            cover_url: Ссылка на обложку. Может содержать плейсхолдер размера.
        """
        _ = self._perform(lambda: self._session.report_track_info(item, title, cover_url))

    def report_error(self, item: QueueItem, error: BaseException) -> None:
        """Сообщает, что трек не удалось воспроизвести.

        Трек пропускается. После :attr:`yandex_music.ynison.playback.PlayerSettings.max_consecutive_errors`
        ошибок подряд воспроизведение останавливается.

        Args:
            item: Трек, полученный в :meth:`yandex_music.ynison.playback.PlayerHandler.load`.
            error: Причина.
        """
        _ = self._perform(lambda: self._session.report_error(item, error))
