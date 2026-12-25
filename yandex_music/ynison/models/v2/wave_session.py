"""Модель WaveSession."""

from dataclasses import dataclass, field
from typing import List, Optional

from yandex_music.ynison.models.v2._codec import STRING, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.track_playable import TrackPlayable


@dataclass
class WaveSession(YnisonV2Message):
    """Единственная rotor-сессия рекомендательного продолжения очереди.

    Attributes:
        session_id (:obj:`str`): Идентификатор rotor-сессии. Не изменяется в рамках этой очереди.
        seeds (:obj:`list` из :obj:`str`): Список сидов, по которым была инициализирована rotor-сессия.
        next_recommended_playable (:obj:`yandex_music.ynison.models.v2.TrackPlayable`, optional):
            Следующий рекомендованный трек. Обязательно должен содержать ``TrackPlayable.batch_id``.

            Не дублируется в ``WaveQueue.playable_list``. Перед началом воспроизведения переносится в
            ``WaveQueue.playable_list``.
    """

    session_id: str = field(default='', metadata=wire(STRING))
    seeds: List[str] = field(default_factory=list, metadata=wire(RepeatedCodec(STRING)))
    next_recommended_playable: Optional[TrackPlayable] = field(default=None, metadata=wire(MessageCodec(TrackPlayable)))
