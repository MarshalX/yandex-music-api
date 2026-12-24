"""Сборка тела запроса из моделей."""

from typing import TYPE_CHECKING, Dict

if TYPE_CHECKING:
    from yandex_music import JSONType, YandexMusicModel


def to_request_body(obj: 'YandexMusicModel') -> Dict[str, 'JSONType']:
    """Сериализация модели для отправки без незаполненных полей.

    Args:
        obj (:obj:`yandex_music.YandexMusicModel`): Отправляемый объект.

    Returns:
        :obj:`dict`: Тело запроса с ключами в camelCase.
    """
    data = obj.to_dict(for_request=True)
    if not isinstance(data, dict):
        return {}

    return {key: value for key, value in data.items() if value is not None}
