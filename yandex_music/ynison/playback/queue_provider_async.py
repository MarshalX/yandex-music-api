import abc
from typing import Sequence

from yandex_music.ynison.playback.queue import Queue
from yandex_music.ynison.playback.queue_item import QueueItem
from yandex_music.ynison.playback.source import Source
from yandex_music.ynison.playback.start_options import StartOptions


class QueueProviderAsync(abc.ABC):
    """Интерфейс, через который :class:`yandex_music.ynison.YnisonPlayerAsync` получает треки.

    Нужен для запуска источников методом `start` и для продолжения волны.
    """

    @abc.abstractmethod
    async def build(self, source: Source, options: StartOptions) -> Queue:
        """Собирает очередь из источника.

        Args:
            source: Источник.
            options: Настройки запуска.

        Returns:
            :obj:`yandex_music.ynison.playback.Queue`: Готовая очередь.
        """

    @abc.abstractmethod
    async def extend(self, queue: Queue) -> Sequence[QueueItem]:
        """Получает следующие рекомендации волны.

        Результат отбрасывается, если за время запроса очередь заменило другое устройство. После ошибки сети
        запрос повторяется с растущей паузой, о каждой неудачной попытке сообщает `on_error`.

        Args:
            queue: Текущая очередь с заполненной сессией волны.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison.playback.QueueItem`: Новые рекомендации
                или пустой список, если их больше нет.
        """
