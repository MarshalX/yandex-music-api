"""Состояние очереди, которое видел пульт."""

from dataclasses import dataclass
from typing import Optional, Tuple

from yandex_music.ynison.playback import QueueItem


@dataclass(frozen=True)
class WindowView:
    """Класс, представляющий часть полной очереди, которую видел пульт.

    Attributes:
        items (:obj:`tuple` из :obj:`yandex_music.ynison.playback.QueueItem`): Элементы полной очереди.
        shuffle (:obj:`tuple` из :obj:`int`, optional): Порядок воспроизведения этих элементов.
        current_index (:obj:`int`): Индекс текущего элемента.
        live_index (:obj:`int`): Индекс последнего достигнутого элемента волны.
        version_id (:obj:`str`): Идентификатор версии, под которой состояние видел пульт.
        author_id (:obj:`str`): Пульт, который прислал состояние со ссылкой на исходное.
        base_id (:obj:`str`): Идентификатор версии исходного состояния. Пустая строка, если ссылки не было.
        is_whole (:obj:`bool`): Видна ли в состоянии вся очередь.
    """

    items: Tuple[QueueItem, ...]
    shuffle: Optional[Tuple[int, ...]]
    current_index: int
    live_index: int
    version_id: str = ''
    author_id: str = ''
    base_id: str = ''
    is_whole: bool = False
