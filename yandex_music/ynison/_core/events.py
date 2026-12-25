"""Слушатели событий сессии."""

from typing import TYPE_CHECKING, Callable, Generic, List, Optional, Tuple, TypeVar

from yandex_music.ynison._core.calls import Call, CallKind

if TYPE_CHECKING:
    from yandex_music.exceptions import YnisonError
    from yandex_music.ynison.playback import ConnectionState, PlaybackDevice, PlaybackState, Queue

PayloadT = TypeVar('PayloadT')


class ListenerRegistry(Generic[PayloadT]):
    """Слушатели одного события."""

    def __init__(self) -> None:
        self.listeners: List[Callable[[PayloadT], object]] = []

    def remove(self, listener: Callable[..., object]) -> None:
        """Удаляет слушателя, если он зарегистрирован.

        Args:
            listener: Слушатель.
        """
        self.listeners = [item for item in self.listeners if item != listener]

    def make_calls(self, payload: PayloadT) -> List[Call]:
        """Создаёт вызовы всех слушателей.

        Args:
            payload: Данные события.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._core.calls.Call`: Вызовы в порядке регистрации.
        """
        return [self._make_call(listener, payload) for listener in self.listeners]

    def notify(self, payload: PayloadT) -> None:
        """Сразу вызывает всех слушателей. Подходит только для внутренних слушателей, которые не блокируют.

        Args:
            payload: Данные события.
        """
        for listener in self.listeners:
            _ = listener(payload)

    @staticmethod
    def _make_call(listener: Callable[[PayloadT], object], payload: PayloadT) -> Call:
        return Call(CallKind.EVENT, lambda: listener(payload))


class SessionEvents:
    """Все события сессии.

    Attributes:
        playback (:obj:`ListenerRegistry`): Изменился трек, пауза, позиция или настройки.
        queue (:obj:`ListenerRegistry`): Изменилась очередь.
        devices (:obj:`ListenerRegistry`): Изменился список устройств.
        active_device (:obj:`ListenerRegistry`): Изменилось активное устройство.
        connection (:obj:`ListenerRegistry`): Изменилось состояние подключения.
        error (:obj:`ListenerRegistry`): Произошла ошибка, после которой работа продолжается.
        finished (:obj:`ListenerRegistry`): Элемент доиграл до конца. Внутреннее событие: приходит сразу, до выбора
            следующего элемента.
        measured (:obj:`ListenerRegistry`): Плеер уточнил позицию. Внутреннее событие: приходит сразу с состояниями
            до и после уточнения.
    """

    def __init__(self) -> None:
        self.playback: ListenerRegistry[PlaybackState] = ListenerRegistry()
        self.queue: ListenerRegistry[Queue] = ListenerRegistry()
        self.devices: ListenerRegistry[Tuple[PlaybackDevice, ...]] = ListenerRegistry()
        self.active_device: ListenerRegistry[Optional[PlaybackDevice]] = ListenerRegistry()
        self.connection: ListenerRegistry[ConnectionState] = ListenerRegistry()
        self.error: ListenerRegistry[YnisonError] = ListenerRegistry()
        self.finished: ListenerRegistry[PlaybackState] = ListenerRegistry()
        self.measured: ListenerRegistry[Tuple[PlaybackState, PlaybackState]] = ListenerRegistry()

    def remove(self, listener: Callable[..., object]) -> None:
        """Удаляет слушателя из всех событий.

        Args:
            listener: Слушатель.
        """
        self.playback.remove(listener)
        self.queue.remove(listener)
        self.devices.remove(listener)
        self.active_device.remove(listener)
        self.connection.remove(listener)
        self.error.remove(listener)
        self.finished.remove(listener)
        self.measured.remove(listener)
