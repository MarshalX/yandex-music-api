"""Скорость воспроизведения из фреймов сервера."""

import logging

from yandex_music.ynison._core.commands.set_speed import is_valid_speed

logger = logging.getLogger('yandex_music.ynison')


def decode_speed(speed: float) -> float:
    """Заменяет недопустимую скорость обычной.

    Args:
        speed: Скорость из фрейма. `0` означает, что поле не заполнено.

    Returns:
        :obj:`float`: Скорость больше нуля.
    """
    if is_valid_speed(speed):
        return speed
    if speed != 0:
        logger.warning('Ynison: недопустимая скорость %s заменена на обычную', speed)

    return 1.0
