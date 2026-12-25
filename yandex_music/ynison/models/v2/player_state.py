"""Модель PlayerState."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import wire
from yandex_music.ynison.models.v2.fallback_playable_meta import FallbackPlayableMeta
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.player_options import PlayerOptions
from yandex_music.ynison.models.v2.player_queue import PlayerQueue
from yandex_music.ynison.models.v2.playing_status import PlayingStatus


@dataclass
class PlayerState(YnisonV2Message):
    """Полное состояние плеера.

    Все top-level поля PlayerState обязательны к заполнению.

    Attributes:
        playing_status (:obj:`yandex_music.ynison.models.v2.PlayingStatus`, optional): Статус воспроизведения.
        queue (:obj:`yandex_music.ynison.models.v2.PlayerQueue`, optional): Очередь воспроизведения.
        options (:obj:`yandex_music.ynison.models.v2.PlayerOptions`, optional): Настройки воспроизведения.
        fallback_meta (:obj:`yandex_music.ynison.models.v2.FallbackPlayableMeta`, optional): Fallback-метаданные.
    """

    playing_status: Optional[PlayingStatus] = field(default=None, metadata=wire(MessageCodec(PlayingStatus)))
    queue: Optional[PlayerQueue] = field(default=None, metadata=wire(MessageCodec(PlayerQueue)))
    options: Optional[PlayerOptions] = field(default=None, metadata=wire(MessageCodec(PlayerOptions)))
    fallback_meta: Optional[FallbackPlayableMeta] = field(
        default=None, metadata=wire(MessageCodec(FallbackPlayableMeta))
    )
