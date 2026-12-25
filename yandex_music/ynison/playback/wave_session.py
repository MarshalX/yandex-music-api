from dataclasses import dataclass
from typing import Tuple

from yandex_music.ynison.playback.queue_item import QueueItem


@dataclass(frozen=True)
class WaveSession:
    """Класс, представляющий сессию рекомендаций, которая продолжает очередь.

    Attributes:
        session_id (:obj:`str`): Идентификатор сессии радио.
        seeds (:obj:`tuple` из :obj:`str`): Сиды, по которым запущена сессия.
        recommended (:obj:`tuple` из :obj:`yandex_music.ynison.playback.QueueItem`): Следующие рекомендованные
            треки. В самой очереди не повторяются и переносятся в неё перед воспроизведением.
    """

    session_id: str
    seeds: Tuple[str, ...] = ()
    recommended: Tuple[QueueItem, ...] = ()
