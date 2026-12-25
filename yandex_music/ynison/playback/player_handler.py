import abc
from typing import Awaitable, Optional

from yandex_music.ynison.playback.queue_item import QueueItem


class PlayerHandler(abc.ABC):
    """Интерфейс, через который библиотека управляет звуком приложения.

    Методы вызываются по одному, в порядке поступления команд, и не задерживают приём состояний.
    Для :class:`yandex_music.ynison.YnisonPlayer` методы обычные, для
    :class:`yandex_music.ynison.YnisonPlayerAsync` могут быть корутинами.

    Команды, которые отменил более новый :meth:`load` или :meth:`stop`, не вызываются.

    Скорость сохраняется между треками: :meth:`set_speed` вызывается, только когда она меняется,
    в том числе сразу после :meth:`load`. Если плеер сбрасывает её при загрузке, восстановите сами.
    Исключение любого метода, кроме :meth:`load`, попадает в `on_error` и не останавливает работу.
    """

    @abc.abstractmethod
    def load(self, item: QueueItem, position_ms: int, paused: bool) -> Optional[Awaitable[None]]:
        """Загружает элемент очереди вместо текущего.

        Исключение считается ошибкой воспроизведения: трек будет пропущен.
        Пока метод выполняется, отчёты о позиции и конце трека относятся к прежнему треку и игнорируются.

        Args:
            item: Элемент очереди.
            position_ms: Начальная позиция в миллисекундах.
            paused: Начать ли на паузе.
        """

    @abc.abstractmethod
    def play(self) -> Optional[Awaitable[None]]:
        """Продолжает воспроизведение."""

    @abc.abstractmethod
    def pause(self) -> Optional[Awaitable[None]]:
        """Ставит воспроизведение на паузу."""

    @abc.abstractmethod
    def seek(self, position_ms: int) -> Optional[Awaitable[None]]:
        """Перематывает текущий элемент.

        Args:
            position_ms: Новая позиция в миллисекундах.
        """

    @abc.abstractmethod
    def stop(self) -> Optional[Awaitable[None]]:
        """Останавливает звук: воспроизведение забрало другое устройство или очередь опустела."""

    @abc.abstractmethod
    def set_volume(self, volume: float) -> Optional[Awaitable[None]]:
        """Меняет громкость устройства.

        Args:
            volume: Громкость от `0.0` до `1.0`.
        """

    @abc.abstractmethod
    def set_speed(self, speed: float) -> Optional[Awaitable[None]]:
        """Меняет скорость воспроизведения.

        Args:
            speed: Скорость, где `1.0` это обычная.
        """
