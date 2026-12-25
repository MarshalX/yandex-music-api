from dataclasses import dataclass, field
from typing import Optional, Sequence, Tuple

from yandex_music.ynison.playback.analytics import Analytics
from yandex_music.ynison.playback.queue_item import QueueItem
from yandex_music.ynison.playback.queue_type import QueueType
from yandex_music.ynison.playback.repeat_mode import RepeatMode
from yandex_music.ynison.playback.source import Source
from yandex_music.ynison.playback.state_version import StateVersion
from yandex_music.ynison.playback.wave_session import WaveSession


@dataclass(frozen=True)
class Queue:
    """Класс, представляющий очередь воспроизведения.

    Индексы всегда относятся к исходному порядку :attr:`items`, перемешивание хранится отдельно.
    Очередь неизменяема: команды плеера создают новую.

    Attributes:
        type (:obj:`yandex_music.ynison.playback.QueueType`): Тип очереди.
        items (:obj:`tuple` из :obj:`yandex_music.ynison.playback.QueueItem`): Элементы в исходном порядке.
        current_index (:obj:`int`): Индекс текущего элемента. `-1` для пустой очереди.
        live_index (:obj:`int`): Индекс последнего достигнутого элемента, если очередь продолжает волна.
            Без волны равен размеру очереди.
        repeat_mode (:obj:`yandex_music.ynison.playback.RepeatMode`): Режим повтора.
        shuffle (:obj:`tuple` из :obj:`int`, optional): Порядок воспроизведения: перестановка индексов
            :attr:`items`. :obj:`None`, если перемешивание выключено.
        id (:obj:`str`): Идентификатор очереди нейромузыки, FM-радио или видеоклипов.
        source (:obj:`yandex_music.ynison.playback.Source`, optional): Сущность, из которой запущена очередь.
        wave (:obj:`yandex_music.ynison.playback.WaveSession`, optional): Сессия рекомендаций.
        analytics (:obj:`yandex_music.ynison.playback.Analytics`): Метки для отчётов.
        version (:obj:`yandex_music.ynison.playback.StateVersion`): Версия последнего изменения.
        generation (:obj:`int`): Номер, который меняется, когда очередь заменена
            или изменена другим устройством. Собственные правки его сохраняют.
        is_start_replaced (:obj:`bool`): Начинается ли новая очередь не с заданного трека, потому что он недоступен.
            Такой трек играет с начала. Используется только при запуске источника.
        raw (:obj:`object`, optional): Исходное сообщение протокола. Нужно, чтобы вернуть серверу неизвестные поля.
    """

    type: QueueType = QueueType.EMPTY
    items: Tuple[QueueItem, ...] = ()
    current_index: int = -1
    live_index: int = -1
    repeat_mode: RepeatMode = RepeatMode.NONE
    shuffle: Optional[Tuple[int, ...]] = None
    id: str = ''
    source: Optional[Source] = None
    wave: Optional[WaveSession] = None
    analytics: Analytics = field(default_factory=Analytics)
    version: StateVersion = field(default_factory=StateVersion, compare=False)
    generation: int = field(default=0, compare=False)
    is_start_replaced: bool = field(default=False, repr=False, compare=False)
    raw: Optional[object] = field(default=None, repr=False, compare=False)

    @property
    def current_item(self) -> Optional[QueueItem]:
        """Текущий элемент или :obj:`None`, если очередь пуста."""
        if 0 <= self.current_index < len(self.items):
            return self.items[self.current_index]

        return None

    @property
    def is_shuffled(self) -> bool:
        """Включено ли перемешивание."""
        return self.shuffle is not None

    @classmethod
    def from_items(
        cls,
        items: Sequence[QueueItem],
        source: Optional[Source] = None,
        current_index: int = 0,
        repeat_mode: RepeatMode = RepeatMode.NONE,
        wave: Optional[WaveSession] = None,
    ) -> 'Queue':
        """Создаёт очередь треков.

        Args:
            items: Треки в исходном порядке.
            source: Сущность, из которой взяты треки. Назначается и трекам без своего источника.
            current_index: Индекс первого воспроизводимого трека.
            repeat_mode: Режим повтора.
            wave: Сессия рекомендаций, продолжающая очередь.

        Returns:
            :obj:`yandex_music.ynison.playback.Queue`: Очередь.

        Raises:
            :class:`ValueError`: Если список пуст или индекс вне списка.
        """
        if not 0 <= current_index < len(items):
            raise ValueError(f'Индекс {current_index} вне очереди из {len(items)} элементов')

        return cls(
            type=QueueType.TRACKS,
            items=tuple(item.with_source(source) for item in items),
            current_index=current_index,
            live_index=current_index if wave is not None else len(items),
            repeat_mode=repeat_mode,
            source=source,
            wave=wave,
        )
