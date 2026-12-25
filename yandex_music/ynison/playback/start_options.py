from dataclasses import dataclass
from typing import Optional, Tuple

from yandex_music.ynison.playback.queue_item import QueueItem
from yandex_music.ynison.playback.repeat_mode import RepeatMode


@dataclass(frozen=True)
class StartOptions:
    """Класс, представляющий настройки запуска источника.

    Attributes:
        index (:obj:`int`, optional): Индекс первого трека в исходном порядке. По умолчанию выбирает исполнитель.
        position_ms (:obj:`int`): Начальная позиция в миллисекундах.
        repeat_mode (:obj:`yandex_music.ynison.playback.RepeatMode`): Режим повтора.
        shuffle (:obj:`bool`): Включить ли перемешивание.
        items (:obj:`tuple` из :obj:`yandex_music.ynison.playback.QueueItem`): Уже известные треки волны
            или видеоклипы.
        recommended (:obj:`tuple` из :obj:`yandex_music.ynison.playback.QueueItem`): Уже известные
            рекомендации волны.
        live_index (:obj:`int`, optional): Индекс последнего достигнутого трека волны. По умолчанию равен `index`.
        from_recommendation (:obj:`bool`): Начать волну с первой рекомендации, даже если есть начальные треки.
            `index` при этом не учитывается.
    """

    index: Optional[int] = None
    position_ms: int = 0
    repeat_mode: RepeatMode = RepeatMode.NONE
    shuffle: bool = False
    items: Tuple[QueueItem, ...] = ()
    recommended: Tuple[QueueItem, ...] = ()
    live_index: Optional[int] = None
    from_recommendation: bool = False
