"""Модель PauseCommand."""

from dataclasses import dataclass

from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PauseCommand(YnisonV2Message):
    """Поставить на паузу."""
