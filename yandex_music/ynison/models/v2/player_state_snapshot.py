"""Модель PlayerStateSnapshot."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.player_state import PlayerState
from yandex_music.ynison.models.v2.player_state_version import PlayerStateVersion


@dataclass
class PlayerStateSnapshot(YnisonV2Message):
    """Слепок состояния плеера: состояние и метаданные версии.

    Attributes:
        state (:obj:`yandex_music.ynison.models.v2.PlayerState`, optional): Стейт плеера.
        version (:obj:`yandex_music.ynison.models.v2.PlayerStateVersion`, optional):
            Версия состояния, содержащегося в snapshot.
    """

    state: Optional[PlayerState] = field(default=None, metadata=wire(MessageCodec(PlayerState)))
    version: Optional[PlayerStateVersion] = field(default=None, metadata=wire(MessageCodec(PlayerStateVersion)))
