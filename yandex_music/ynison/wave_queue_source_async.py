"""Асинхронный источник продолжения волны."""

from typing import Sequence

from yandex_music import ClientAsync
from yandex_music.ynison._sources.wave_extension import WaveExtension
from yandex_music.ynison.playback import Queue, QueueItem


class WaveQueueSourceAsync:
    """Асинхронный источник, который продолжает очередь волны.

    Сначала очередь продолжают рекомендации из состояния Ynison: их видят все устройства. Когда они
    заканчиваются, следующие треки запрашиваются у той же сессии радио. Новая сессия не создаётся:
    она дала бы другую последовательность и повторы.

    Note:
        Используется в :class:`yandex_music.ynison.QueueBuilderAsync`. Отдельно нужен, если очереди собирает
        собственная реализация :class:`yandex_music.ynison.playback.QueueProviderAsync`.
    """

    def __init__(self, client: ClientAsync) -> None:
        """Создаёт источник.

        Args:
            client: Клиент Yandex Music.
        """
        self._client = client

    async def extend(self, queue: Queue) -> Sequence[QueueItem]:
        """Получает следующие рекомендации волны.

        Если в пачке только уже игравшие треки, сразу запрашивается следующая, всего не больше трёх.

        Args:
            queue: Текущая очередь.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison.playback.QueueItem`: Новые рекомендации, а если их нет,
                уже сыгранные треки. Пустой список, если сервер завершил волну или ничего не вернул,
                волны нет или следующий трек уже известен.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если сервер не знает сессию волны.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        extension = WaveExtension(queue)
        while not extension.is_finished:
            response = await self._client.rotor_session_tracks(extension.session_id, queue=extension.history)
            extension.receive(response)

        return extension.items
