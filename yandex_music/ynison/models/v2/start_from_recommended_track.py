"""Модель StartFromRecommendedTrack."""

from dataclasses import dataclass

from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class StartFromRecommendedTrack(YnisonV2Message):
    """Начать с первого рекомендованного трека."""
