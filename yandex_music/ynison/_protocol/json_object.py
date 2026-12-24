"""Проверка объектов и массивов JSON."""

from typing import Dict, List

from typing_extensions import TypeGuard


def is_object(value: object) -> TypeGuard[Dict[str, object]]:
    """Проверяет, является ли значение объектом JSON.

    Args:
        value: Значение из JSON.

    Returns:
        :obj:`bool`: Является ли значение словарём.
    """
    return isinstance(value, dict)


def is_array(value: object) -> TypeGuard[List[object]]:
    """Проверяет, является ли значение массивом JSON.

    Args:
        value: Значение из JSON.

    Returns:
        :obj:`bool`: Является ли значение списком.
    """
    return isinstance(value, list)
