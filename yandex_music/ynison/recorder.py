"""Запись обезличенных фреймов Ynison.

Рекордер сохраняет обмен с сервером в файл, из которого можно собрать тест. Без изменений остаётся только
то, что перечислено в описании :class:`FrameRecorder`, остальное заменяется на выдуманные значения.
Одинаковые значения остаются одинаковыми.
"""

import dataclasses
import json
import os
import random
import re
import threading
from bisect import bisect_left
from enum import Enum
from functools import lru_cache
from http import HTTPStatus
from pathlib import Path
from typing import Callable, Dict, FrozenSet, Iterator, List, Mapping, Optional, Pattern, Tuple, Union

import betterproto
from typing_extensions import override

from yandex_music import JSONType
from yandex_music.ynison.models import v2, ynison_redirect, ynison_state

_ENUM_KEYS = frozenset(
    {
        'activity_interception_type',
        'connection_type',
        'entity_context',
        'entity_type',
        'playable_type',
        'recommendation_type',
        'repeat_mode',
        'set_repeat_mode',
        'set_shuffle_mode',
        'shuffle_mode',
        'source_type',
        'type',
    }
)
_INDEX_KEYS = frozenset(
    {
        'current_playable_index',
        'destination_index',
        'index',
        'indices',
        'initial_index',
        'insert_index',
        'key',
        'live_index',
        'live_playable_index',
        'playable_indices',
        'source_index',
        'track_source_key',
        'video_clip_source_key',
    }
)
_POSITION_KEYS = frozenset({'initial_position_ms', 'position_ms', 'progress_ms'})
_TIMESTAMP_KEYS = frozenset({'action_timestamp_ms', 'player_action_timestamp_ms', 'timestamp_ms'})
_CLOCK_KEYS = _POSITION_KEYS | _TIMESTAMP_KEYS | {'duration_ms'}
_SPEED_KEYS = frozenset({'playback_speed', 'speed'})
_ERROR_KEYS = frozenset({'error', 'details', 'extra_headers', 'message'})
_ERROR_CODES = frozenset({'300100001', '300100002', '400090001', '400090004', '400090005'})
_HTTP_CODES = frozenset(str(status.value) for status in HTTPStatus)
_HTTP_PHRASES = frozenset(status.phrase for status in HTTPStatus)
_GRPC_CODES = frozenset(str(code) for code in range(17))
_SPEEDS = frozenset(step / 4 for step in range(17))
_BACKOFF = re.compile(r'[0-9]+(:[0-9]+)*')
_SECONDS = re.compile(r'[0-9]+')

_FILE_MODE = 0o600
_BASE_TIMESTAMP_MS = 1_700_000_000_000
_TIMESTAMP_STEP_MS = 100_000_000
_ORDER_DENSITY = 256
_CLOCKS_DENSITY = 12
_LONG_SERIES = 8
_FAKE_VOLUME = 0.5
_FAKE_GRANULARITY = 16
_FAKE_KEEP_ALIVE_SECONDS = 60
_FAKE_DURATION_MS = (60_000, 300_000)
_MAX_INDEX = 10_000
_MAX_NUMBER = 2**63
_ALIASES_PER_RUN = 100_000
_RUNS = (1, 1_000_000_000)
_HALF_SIZE = 10**9
_MIN_SPLIT_NUMBER = 10**12
_FIRST_HALVES = (100_000_000, 900_000_000)
_RANDOM = random.SystemRandom()

_SAFE_DETAILS: Mapping[str, Callable[[str], bool]] = {
    'command_applied': lambda value: value.lower() in {'true', 'false'},
    'contract_code': lambda value: value == 'CONTRACT_V1_FALLBACK_REQUIRED',
    'grpc_code': lambda value: value in _GRPC_CODES,
    'http_code': lambda value: value in _HTTP_CODES,
    'http_status': lambda value: value in _HTTP_PHRASES,
    'reason': lambda value: value == 'ACTIVE_DEVICE_USES_V1',
    'ynison-backoff-millis': lambda value: value == '0:1000:5000:30000',
    'ynison-error-code': lambda value: value in _ERROR_CODES,
    'ynison-go-away-for-seconds': lambda value: value in {'0', '3600'},
}
_FAKE_DELAYS: Mapping[str, Tuple[Pattern[str], str]] = {
    'ynison-backoff-millis': (_BACKOFF, '0:1000:5000:30000'),
    'ynison-go-away-for-seconds': (_SECONDS, '3600'),
}


class _Order:
    """Заменяет числа так, что от них остаются только порядок и равенство."""

    def __init__(self, minimum: Optional[int] = None, maximum: Optional[int] = None) -> None:
        self._minimum = minimum
        self._maximum = maximum
        self._values: List[int] = []
        self._fakes: Dict[int, int] = {}
        self._ages: Dict[int, int] = {}
        self._latest: Optional[int] = None
        self._is_series = False

    def get(self, value: int) -> Optional[int]:
        """Возвращает замену числа.

        Args:
            value: Настоящее число.

        Returns:
            :obj:`int` | :obj:`None`: Замена или :obj:`None`, если между соседними заменами нет места.
        """
        if value in self._fakes:
            return self._fakes[value]

        index = bisect_left(self._values, value)
        lower, upper = self._get_neighbours(index)
        fake = self._choose(lower, upper)
        if fake is None:
            return None

        self._is_series = self._latest is not None and self._latest in {lower, upper}
        self._latest = fake if lower is not None and upper is not None else None
        self._values.insert(index, value)
        self._fakes[value] = fake
        self._ages[fake] = len(self._ages)

        return fake

    def get_lower(self, value: int) -> Optional[int]:
        """Возвращает замену ближайшего меньшего числа.

        Args:
            value: Настоящее число.

        Returns:
            :obj:`int` | :obj:`None`: Замена или нижняя граница, если меньших чисел не было.
        """
        return self._get_neighbours(bisect_left(self._values, value))[0]

    def _get_neighbours(self, index: int) -> Tuple[Optional[int], Optional[int]]:
        lower = self._fakes[self._values[index - 1]] if index > 0 else self._minimum
        upper = self._fakes[self._values[index]] if index < len(self._values) else self._maximum

        return lower, upper

    def _choose(self, lower: Optional[int], upper: Optional[int]) -> Optional[int]:
        if lower is None:
            return _BASE_TIMESTAMP_MS if upper is None else upper - _TIMESTAMP_STEP_MS
        if upper is None:
            return lower + _TIMESTAMP_STEP_MS

        gap = upper - lower
        if gap <= 1:
            return None
        if self._is_series and lower == self._latest:
            return lower + 1 + gap // _ORDER_DENSITY
        if self._is_series and upper == self._latest:
            return upper - 1 - gap // _ORDER_DENSITY

        return lower + gap // 2


class _TimeOrder(_Order):
    """Порядок меток времени от нескольких часов.

    Метки с одних часов идут подряд, поэтому новая встаёт ближе к тому соседу, который появился позже.
    В длинном ряду меток расстояние до соседа меньше.
    """

    def __init__(self) -> None:
        super().__init__()
        self._previous: Optional[int] = None
        self._series_length = 0

    @override
    def _choose(self, lower: Optional[int], upper: Optional[int]) -> Optional[int]:
        if lower is None or upper is None:
            self._previous = None
            self._series_length = 0

            return super()._choose(lower, upper)

        gap = upper - lower
        if gap <= 1:
            return None

        self._series_length = self._series_length + 1 if self._previous in {lower, upper} else 0
        step = 1 + gap // (_ORDER_DENSITY if self._series_length >= _LONG_SERIES else _CLOCKS_DENSITY)
        self._previous = lower + step if self._ages[lower] > self._ages[upper] else upper - step

        return self._previous


class _Track:
    """Выдуманная длительность и порядок позиций внутри неё."""

    def __init__(self, duration_ms: int, fake_duration_ms: int) -> None:
        self._duration_ms = duration_ms
        self.fake_duration_ms = fake_duration_ms
        self._positions = _Order(0, fake_duration_ms)

    def get_position(self, position_ms: int) -> int:
        """Возвращает замену позиции.

        Args:
            position_ms: Настоящая позиция.

        Returns:
            :obj:`int`: Позиция внутри выдуманной длительности. Конец трека остаётся концом.
        """
        if position_ms <= 0:
            return 0
        if 0 < self._duration_ms <= position_ms:
            return self.fake_duration_ms

        position = self._positions.get(position_ms)

        if position is None:
            position = self._positions.get_lower(position_ms)

        return max(position if position is not None else 0, 1)


class FrameRecorder:
    """Записывает фреймы в файл: по одному JSON-объекту на строку.

    Каждая строка содержит `direction` (`request` или `response`) и `frame`.

    Note:
        Без изменений остаются:

        - имена полей и значения перечислений Ynison первой и второй версии;
        - имена полей ошибок, известные коды и причины ошибок, известные задержки повторов;
        - логические значения, нули, пустые строки и `null`;
        - индексы в очереди меньше 10 000;
        - скорость воспроизведения, кратная 0.25, до 4;
        - вложенность, порядок полей, количество элементов в списках и их порядок;
        - направление и порядок фреймов.

        Числа заменяются числами, строки из цифр строками из цифр, чтобы фрейм разбирали те же модели.

        У целых чисел от 10**12 младшие 9 цифр и остальные старшие заменяются по отдельности, чтобы сохранить
        связь версий. Поэтому видно, что число не меньше 10**12, что его части совпадают с частями других
        чисел и что младшие цифры нулевые.

        Видно и то, какие значения совпадают: например, что трек повторяется в очереди или устройство активно.
        От времени остаётся только порядок событий, от позиции её порядок внутри трека и то, что трек доиграл.
        Длительности случайные и с настоящими не связаны.

        Остальное заменяется: идентификаторы, названия, ссылки, громкость, версии, незнакомые поля и значения.

        Файл доступен только владельцу. В Windows права не меняются.

        Часы устройств могут расходиться с сервером до 2 минут. При большем расхождении запись может
        остановиться, ошибка придёт в `on_error`.

    Пример:
        >>> client.record_frames(FrameRecorder('session.jsonl'))
    """

    def __init__(self, path: Union[str, Path]) -> None:
        """Создаёт рекордер.

        Args:
            path: Файл записи. Существующий файл дополняется, доступ к нему остаётся только у владельца.
        """
        self._path = Path(path)
        self._lock = threading.Lock()
        self._first_alias = _RANDOM.randrange(*_RUNS) * _ALIASES_PER_RUN
        self._aliases: Dict[str, str] = {}
        self._first_half = _RANDOM.randrange(*_FIRST_HALVES)
        self._halves: Dict[int, int] = {0: 0}
        self._times = _TimeOrder()
        self._tracks: Dict[int, _Track] = {}
        self._track = _Track(0, _FAKE_DURATION_MS[0])

    def record_request(self, frame: str) -> None:
        """Записывает фрейм, отправленный серверу.

        Args:
            frame: Фрейм в JSON.
        """
        self._record('request', frame)

    def record_response(self, frame: str) -> None:
        """Записывает фрейм, полученный от сервера.

        Args:
            frame: Фрейм в JSON.
        """
        self._record('response', frame)

    def anonymize(self, frame: str) -> JSONType:
        """Заменяет данные аккаунта в фрейме.

        Args:
            frame: Фрейм в JSON.

        Returns:
            :obj:`JSONType`: Обезличенное содержимое. Для некорректного JSON :obj:`None`.

        Raises:
            :class:`ValueError`: Если нельзя сохранить порядок событий: между двумя метками времени пришло
                слишком много промежуточных.
        """
        try:
            data: JSONType = json.loads(frame)
        except ValueError:
            return None

        for timestamp_ms in sorted(_iter_timestamps('', data)):
            _ = self._get_time(timestamp_ms)

        return self._replace('', data, self._track)

    def _record(self, direction: str, frame: str) -> None:
        with self._lock:
            line = json.dumps({'direction': direction, 'frame': self.anonymize(frame)}, ensure_ascii=False)
            with open(self._path, 'a', encoding='UTF-8', opener=_open_private) as file:
                _ = file.write(f'{line}\n')

    def _replace(self, key: str, value: JSONType, track: _Track) -> JSONType:
        if isinstance(value, dict):
            return self._replace_object(value, track)
        if isinstance(value, str):
            return self._replace_string(key, value, track)
        if isinstance(value, bool) or value is None:
            return value
        if isinstance(value, (int, float)):
            return self._replace_number(key, value, track) if _is_valid_number(value) else 0

        items: List[JSONType] = [self._replace(key, item, track) for item in value]

        return items

    def _replace_object(self, value: Mapping[str, JSONType], track: _Track) -> JSONType:
        names = _get_field_names()
        durations = (_to_number(item) for name, item in value.items() if names.get(name) == 'duration_ms')
        duration_ms = int(next(durations, 0))
        if duration_ms > 0:
            track = self._track = self._get_track(duration_ms)

        result: Dict[str, JSONType] = {}
        for name, item in value.items():
            key = names.get(name)
            if key is None:
                result[self._get_alias('key', name)] = self._replace('', item, track)
            else:
                result[name] = self._replace(key, item, track)

        return result

    def _replace_string(self, key: str, value: str, track: _Track) -> str:
        if value == '' or _is_safe_detail(key, value) or (key in _ENUM_KEYS and value in _get_enum_values()):
            return value
        if _is_delay(key, value):
            return _FAKE_DELAYS[key][1]
        number = _parse_number(key, value)
        if number is not None:
            return str(self._replace_number(key, number, track)) if _is_valid_number(number) else '0'

        return self._get_alias(key if key != '' else 'value', value)

    def _replace_number(self, key: str, value: float, track: _Track) -> float:
        if value == 0 or _is_safe_number(key, value):
            return value
        if key == 'ynison-go-away-for-seconds':
            return int(_FAKE_DELAYS[key][1])

        return self._make_number(key, value, track)

    def _make_number(self, key: str, value: float, track: _Track) -> float:
        fixed = _FIXED_NUMBERS.get(key)
        if fixed is not None:
            return fixed
        if key in _INDEX_KEYS:
            return _MAX_INDEX
        if key in _CLOCK_KEYS:
            return self._replace_clock(key, int(value), track)

        return int(self._get_alias(key, str(value)).rsplit('-', 1)[-1])

    def _replace_clock(self, key: str, value: int, track: _Track) -> int:
        if key in _TIMESTAMP_KEYS:
            return self._get_time(value)
        if key in _POSITION_KEYS:
            return track.get_position(value)

        return self._get_track(value).fake_duration_ms

    def _get_track(self, duration_ms: int) -> _Track:
        if duration_ms not in self._tracks:
            self._tracks[duration_ms] = _Track(duration_ms, _RANDOM.randrange(*_FAKE_DURATION_MS))

        return self._tracks[duration_ms]

    def _get_time(self, timestamp_ms: int) -> int:
        fake = self._times.get(timestamp_ms)
        if fake is None:
            raise ValueError('Нельзя сохранить порядок событий в записи')

        return fake

    def _get_alias(self, key: str, value: str) -> str:
        if value not in self._aliases:
            self._aliases[value] = self._make_alias(key, value)

        return self._aliases[value]

    def _make_alias(self, key: str, value: str) -> str:
        number = _parse_integer(value)
        if number is not None and number >= _MIN_SPLIT_NUMBER and str(number) == value:
            return str(self._replace_halves(number))

        alias = self._first_alias + len(self._aliases) + 1

        return str(alias) if number is not None else f'{key}-{alias}'

    def _replace_halves(self, number: int) -> int:
        """Заменяет старшие и младшие цифры числа по отдельности.

        Старшие цифры номера версии могут повторять младшие цифры номера исходного состояния. Равные части
        получают равные замены, поэтому связь версий сохраняется.
        """
        high, low = divmod(number, _HALF_SIZE)

        return self._get_half(high) * _HALF_SIZE + self._get_half(low)

    def _get_half(self, half: int) -> int:
        return self._halves.setdefault(half, self._first_half + len(self._halves))


_FIXED_NUMBERS: Mapping[str, float] = {
    'keep_alive_time_seconds': _FAKE_KEEP_ALIVE_SECONDS,
    'keep_alive_timeout_seconds': _FAKE_KEEP_ALIVE_SECONDS,
    'playback_speed': 1.0,
    'speed': 1.0,
    'volume': _FAKE_VOLUME,
    'volume_granularity': _FAKE_GRANULARITY,
}


def _is_valid_number(value: float) -> bool:
    return abs(value) < _MAX_NUMBER


def _parse_integer(value: str) -> Optional[int]:
    try:
        return int(value)
    except ValueError:
        return None


def _parse_number(key: str, value: str) -> Optional[float]:
    if key in _INDEX_KEYS or key in _CLOCK_KEYS:
        return _parse_integer(value)
    if key not in _FIXED_NUMBERS:
        return None

    try:
        return float(value)
    except ValueError:
        return None


def _is_safe_detail(key: str, value: str) -> bool:
    is_safe = _SAFE_DETAILS.get(key)

    return is_safe is not None and is_safe(value)


def _is_delay(key: str, value: str) -> bool:
    delay = _FAKE_DELAYS.get(key)

    return delay is not None and delay[0].fullmatch(value) is not None


def _is_safe_number(key: str, value: float) -> bool:
    if key in _INDEX_KEYS:
        return isinstance(value, int) and abs(value) < _MAX_INDEX
    if key in _SPEED_KEYS:
        return value in _SPEEDS
    if key in _ENUM_KEYS:
        return value in _get_enum_numbers()

    return _is_safe_detail(key, str(value))


def _to_number(value: JSONType) -> float:
    if isinstance(value, str):
        value = _parse_integer(value)

    is_number = isinstance(value, (int, float)) and not isinstance(value, bool)

    return value if is_number and _is_valid_number(value) else 0


def _iter_timestamps(key: str, value: JSONType) -> Iterator[int]:
    if isinstance(value, dict):
        for name, item in value.items():
            yield from _iter_timestamps(_get_field_names().get(name, ''), item)
    elif isinstance(value, list):
        for item in value:
            yield from _iter_timestamps(key, item)
    elif key in _TIMESTAMP_KEYS:
        timestamp_ms = int(_to_number(value))
        if timestamp_ms != 0:
            yield timestamp_ms


def _open_private(path: str, flags: int) -> int:
    descriptor = os.open(path, flags, _FILE_MODE)
    try:
        Path(path).chmod(_FILE_MODE)
    except OSError:
        os.close(descriptor)
        raise

    return descriptor


def _iter_schema_classes() -> Iterator[type]:
    for module in (ynison_state, ynison_redirect, v2):
        yield from (item for item in vars(module).values() if isinstance(item, type))


@lru_cache(maxsize=None)
def _get_field_names() -> Mapping[str, str]:
    fields = [
        field.name.strip('_')
        for schema_class in _iter_schema_classes()
        if dataclasses.is_dataclass(schema_class)
        for field in dataclasses.fields(schema_class)
        if not field.name.startswith('_')
    ]
    names: Dict[str, str] = {name: name for name in (*_ERROR_KEYS, *_SAFE_DETAILS)}

    for field in fields:
        key = field[: -len('_optional')] if field.endswith('_optional') else field
        for name in (field, key):
            names[name] = key
            names[_to_camel_case(name)] = key

    return names


def _iter_enum_members() -> Iterator[Tuple[str, object]]:
    for schema_class in _iter_schema_classes():
        if issubclass(schema_class, (Enum, betterproto.Enum)):
            yield from ((name, member.value) for name, member in schema_class.__members__.items())


@lru_cache(maxsize=None)
def _get_enum_values() -> FrozenSet[str]:
    return frozenset(name for name, _ in _iter_enum_members())


@lru_cache(maxsize=None)
def _get_enum_numbers() -> FrozenSet[object]:
    return frozenset(number for _, number in _iter_enum_members())


def _to_camel_case(name: str) -> str:
    first, *rest = name.split('_')

    return first + ''.join(word.capitalize() for word in rest)
