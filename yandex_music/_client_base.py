import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional, Sequence, Union

from typing_extensions import TypeGuard

from yandex_music import Album, Artist, JSONType, Playlist, Status, Track, YandexMusicObject
from yandex_music.utils.schema_mismatch import SchemaMismatchHandler

de_list = {
    'artist': Artist.de_list,
    'album': Album.de_list,
    'track': Track.de_list,
    'playlist': Playlist.de_list,
}

logging.getLogger(__name__).addHandler(logging.NullHandler())

UserIdType = Optional[Union[str, int]]
TimestampType = Optional[Union[str, float, int]]


def is_dict(data: Optional[JSONType]) -> TypeGuard[Dict[str, JSONType]]:
    """TypeGuard для сужения JSONType до словаря."""
    return isinstance(data, dict)


def to_str_list(values: Union[Sequence[Union[str, int]], str, int]) -> List[str]:
    """Приводит одно значение или список значений к списку строк."""
    if isinstance(values, (str, int)):
        return [str(values)]

    return [str(value) for value in values]


def utc_now_iso() -> str:
    """Текущее время в UTC в формате ISO 8601 с миллисекундами (например, `2024-01-01T12:00:00.000Z`)."""
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


class ClientBase(YandexMusicObject):
    """Базовый класс клиента с объявлениями общих атрибутов.

    Предоставляет аннотации типов для атрибутов, общих между синхронным и асинхронным клиентами.
    Используется как базовый класс для миксинов, чтобы средства проверки типов видели общие атрибуты.
    """

    logger: logging.Logger
    token: Optional[str]
    base_url: str
    report_unknown_fields: bool
    strict: bool
    on_schema_mismatch: Optional[SchemaMismatchHandler]
    language: str
    device: str
    me: Optional[Status] = None
    account_uid: Optional[int] = None
