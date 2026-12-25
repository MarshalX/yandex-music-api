from dataclasses import replace
from typing import Optional

from yandex_music.exceptions import YnisonQueueBoundaryError
from yandex_music.ynison.playback import PlaybackState, PlaybackStatus, Queue


def restart_status(state: PlaybackState, queue: Queue, now_ms: int, paused: Optional[bool] = None) -> PlaybackStatus:
    """Создаёт статус для начала текущего элемента очереди.

    Args:
        state: Состояние до смены элемента.
        queue: Очередь после смены элемента.
        now_ms: Текущее unix-время в миллисекундах.
        paused: Начать ли на паузе. По умолчанию пауза сохраняется.

    Returns:
        :obj:`yandex_music.ynison.playback.PlaybackStatus`: Статус с нулевой позицией.
    """
    item = queue.current_item

    return replace(
        state.status,
        position_ms=0,
        duration_ms=item.duration_ms if item is not None else 0,
        paused=paused if paused is not None else state.status.paused,
        timestamp_ms=now_ms,
    )


def freeze_status(status: PlaybackStatus, now_ms: int) -> PlaybackStatus:
    """Пересчитывает позицию на текущий момент.

    Args:
        status: Статус.
        now_ms: Текущее unix-время в миллисекундах.

    Returns:
        :obj:`yandex_music.ynison.playback.PlaybackStatus`: Статус с актуальной позицией.
    """
    return replace(status, position_ms=status.get_position_ms(now_ms), timestamp_ms=now_ms)


def limit_status(status: PlaybackStatus) -> PlaybackStatus:
    """Готовит статус к отправке: на позицию больше длительности сервер отвечает ошибкой и закрывает соединение.

    Args:
        status: Статус.

    Returns:
        :obj:`yandex_music.ynison.playback.PlaybackStatus`: Статус с позицией от нуля до длительности.
            Пока длительность неизвестна, позиция равна нулю.
    """
    duration_ms = max(0, status.duration_ms)
    position_ms = min(max(0, status.position_ms), duration_ms)

    return replace(status, position_ms=position_ms, duration_ms=duration_ms)


def require_item(state: PlaybackState) -> None:
    """Проверяет, что в очереди есть текущий элемент.

    Args:
        state: Состояние.

    Raises:
        :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если очередь пуста.
    """
    if state.current_item is None:
        raise YnisonQueueBoundaryError('Очередь пуста')
