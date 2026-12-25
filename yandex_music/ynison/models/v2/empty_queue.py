"""Модель EmptyQueue."""

from dataclasses import dataclass

from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class EmptyQueue(YnisonV2Message):
    """Пустая очередь.

    Может прийти, например, новому пользователю.
    """
