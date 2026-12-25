"""Модель NextCommand."""

from dataclasses import dataclass

from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class NextCommand(YnisonV2Message):
    """Следующий трек."""
