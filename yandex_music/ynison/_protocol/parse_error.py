"""Ошибки разбора фреймов без содержимого фрейма."""

from yandex_music.exceptions import YnisonError


def make_parse_error(message_class: type, error: Exception) -> YnisonError:
    """Создаёт ошибку разбора сообщения.

    Текст исходной ошибки остаётся, только если это :class:`TypeError`: в нём названия полей и типов.
    Остальные стандартные исключения показывают само значение.

    Args:
        message_class: Класс сообщения.
        error: Исходная ошибка.

    Returns:
        :class:`yandex_music.exceptions.YnisonError`: Исключение (не выброшенное).
    """
    details = f': {error}' if isinstance(error, TypeError) else ''

    return YnisonError(f'Не удалось разобрать {message_class.__name__}: {type(error).__name__}{details}')
