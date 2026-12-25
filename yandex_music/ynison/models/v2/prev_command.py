"""Модель PrevCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import BOOL, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PrevCommand(YnisonV2Message):
    """Предыдущий трек.

    Attributes:
        force (:obj:`bool`):
            true - безусловно перейти к предыдущему треку. false - перемотать в начало текущего (если прогресс >
            порога), иначе предыдущий.
    """

    force: bool = field(default=False, metadata=wire(BOOL))
