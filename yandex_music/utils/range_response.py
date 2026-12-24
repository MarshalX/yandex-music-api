"""Ответ сервера на запрос части файла."""

import re
from dataclasses import dataclass
from http import HTTPStatus
from typing import Generic, Mapping, Optional, TypeVar

from yandex_music.exceptions import YandexMusicError

BLOCK_SIZE = 64 * 1024
""":obj:`int`: Наибольший размер блока в байтах."""

SMALL_BLOCK_SIZE = 1024
""":obj:`int`: Размер блока в байтах, когда прочитать уже полученные данные без ожидания нельзя."""

CONTENT_RANGE_PATTERN = re.compile(r'bytes (\d+)-\d+/(\d+)')

BlocksT = TypeVar('BlocksT')


@dataclass
class RangeResponse(Generic[BlocksT]):
    """Часть файла от запрошенного байта до конца.

    Attributes:
        size (:obj:`int` | :obj:`None`): Полный размер файла в байтах, если сервер его сообщил.
        blocks (:obj:`Iterator` | :obj:`AsyncIterator`): Блоки данных.
    """

    size: Optional[int]
    blocks: BlocksT


def parse_file_size(status_code: int, headers: Mapping[str, str], start: int) -> Optional[int]:
    """Проверяет, что сервер вернул запрошенную часть файла, и возвращает полный размер.

    Note:
        Сервер вправе не поддерживать `Range` и вернуть файл целиком. Такой ответ подходит только при загрузке с начала.

    Args:
        status_code (:obj:`int`): HTTP статус код.
        headers (:obj:`Mapping`): Заголовки ответа без учёта регистра.
        start (:obj:`int`): Номер запрошенного байта.

    Returns:
        :obj:`int` | :obj:`None`: Полный размер файла в байтах, если сервер его сообщил.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Если сервер вернул не ту часть файла.
    """
    if status_code == HTTPStatus.OK and start == 0:
        content_length = headers.get('Content-Length')

        return int(content_length) if content_length is not None else None

    if status_code != HTTPStatus.PARTIAL_CONTENT:
        raise YandexMusicError(f'Server ignored Range header: expected status 206, got {status_code}')

    content_range = headers.get('Content-Range')
    match = CONTENT_RANGE_PATTERN.fullmatch(content_range if content_range is not None else '')
    if match is None or int(match.group(1)) != start:
        raise YandexMusicError(f'Unexpected Content-Range for start {start}: {content_range}')

    return int(match.group(2))
