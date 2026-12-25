"""Модель PlayCommand."""

from dataclasses import dataclass

from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PlayCommand(YnisonV2Message):
    """Начать воспроизведение (после паузы)."""
