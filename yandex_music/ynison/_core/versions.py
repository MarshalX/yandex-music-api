"""Порядок версий: свои ожидающие правки, эхо и чужие изменения."""

import enum
from collections import deque
from dataclasses import dataclass, replace
from typing import Deque, Optional

from yandex_music.ynison.playback import PlaybackStatus, StateVersion

_HISTORY_SIZE = 64
_MAX_SENT_STATUSES = 4096
_SENT_STATUS_TTL_MS = 10_000
_ECHO_TOLERANCE_MS = 1
_LINK_SIZE = 10**9


def link_version(version: StateVersion, base_id: str) -> StateVersion:
    """Добавляет в номер версии ссылку на состояние, от которого сделана правка.

    Номер версии v1 случаен и меньше `10**18`. Старшая половина заменяется младшей половиной номера исходного
    состояния, младшая остаётся случайной. Для сервера и других приложений это обычный номер.

    Args:
        version: Версия правки.
        base_id: Идентификатор версии исходного состояния.

    Returns:
        :obj:`yandex_music.ynison.playback.StateVersion`: Версия со ссылкой или прежняя, если номера не числовые.
    """
    if not version.id.isdecimal() or not base_id.isdecimal():
        return version

    link = int(base_id) % _LINK_SIZE

    return replace(version, id=str(link * _LINK_SIZE + int(version.id) % _LINK_SIZE)) if link > 0 else version


def is_linked_version(version: StateVersion, base_id: str) -> bool:
    """Проверяет, что правка сделана от заданного состояния.

    Args:
        version: Версия правки.
        base_id: Идентификатор версии предполагаемого исходного состояния.

    Returns:
        :obj:`bool`: Ссылается ли версия на это состояние.
    """
    if not version.id.isdecimal() or not base_id.isdecimal():
        return False

    link = int(base_id) % _LINK_SIZE

    return link > 0 and int(version.id) // _LINK_SIZE == link


class VersionLinker:
    """Выдаёт версиям правок ссылки на исходное состояние и номера без повторов.

    Младшая половина номера случайна только у первой правки, дальше она увеличивается на единицу: случайные
    девять цифр повторились бы уже через десятки тысяч правок одного состояния.
    """

    def __init__(self) -> None:
        self._number: Optional[int] = None

    def link(self, version: StateVersion, base_id: str) -> StateVersion:
        """Добавляет в версию ссылку на исходное состояние.

        Args:
            version: Новая версия правки.
            base_id: Идентификатор версии исходного состояния.

        Returns:
            :obj:`yandex_music.ynison.playback.StateVersion`: Версия со ссылкой или прежняя, если номера не числовые.
        """
        linked = link_version(version, base_id)
        if linked is version:
            return version

        self._number = int(version.id) % _LINK_SIZE if self._number is None else (self._number + 1) % _LINK_SIZE

        return link_version(replace(version, id=str(self._number)), base_id)


class VersionOrigin(enum.Enum):
    """Происхождение версии, пришедшей от сервера.

    Attributes:
        CONFIRMED: Последняя собственная правка, сервер её принял.
        STALE: Собственная правка, после которой уже отправлена более новая.
        KNOWN: Чужое изменение, которое уже обработано.
        NEW: Новое чужое изменение.
        UNVERSIONED: Сервер не указал версию.
    """

    CONFIRMED = 'confirmed'
    STALE = 'stale'
    KNOWN = 'known'
    NEW = 'new'
    UNVERSIONED = 'unversioned'


@dataclass
class _ForgottenVersions:
    device_id: str
    first_ms: int
    last_ms: int

    def add(self, version: StateVersion) -> None:
        self.first_ms = min(self.first_ms, version.timestamp_ms)
        self.last_ms = max(self.last_ms, version.timestamp_ms)

    def contains(self, version: StateVersion) -> bool:
        is_own_device = self.device_id != '' and version.device_id == self.device_id

        return is_own_device and self.first_ms <= version.timestamp_ms <= self.last_ms


class VersionTracker:
    """Отслеживает версии одной части состояния: очереди или статуса.

    Последние собственные версии узнаются по идентификатору. Более старые, вытесненные из истории, узнаются
    по идентификатору устройства и времени между первой и последней вытесненной. Поэтому состояние прошлого
    запуска и новые правки другого подключения с тем же устройством остаются чужими.
    """

    def __init__(self, pending_ttl_ms: int) -> None:
        """Создаёт пустую историю версий.

        Args:
            pending_ttl_ms: Сколько миллисекунд правка ждёт подтверждения сервера.
        """
        self._pending_ttl_ms = pending_ttl_ms
        self._own: Deque[StateVersion] = deque()
        self._forgotten: Optional[_ForgottenVersions] = None
        self._foreign: Deque[str] = deque(maxlen=_HISTORY_SIZE)
        self._pending_since_ms: Optional[int] = None
        self._is_cancelled = False

    def register(self, version: StateVersion, now_ms: int) -> None:
        """Запоминает собственную правку до её отправки.

        Args:
            version: Версия правки.
            now_ms: Текущее время в миллисекундах.
        """
        self._own.append(version)
        if len(self._own) > _HISTORY_SIZE:
            self._forget(self._own.popleft())

        self._pending_since_ms = now_ms
        self._is_cancelled = False

    def has_pending(self, now_ms: int) -> bool:
        """Проверяет, есть ли правка, которую сервер ещё не подтвердил.

        Args:
            now_ms: Текущее время в миллисекундах.

        Returns:
            :obj:`bool`: Есть ли действующая ожидающая правка.
        """
        return self._pending_since_ms is not None and now_ms - self._pending_since_ms < self._pending_ttl_ms

    def confirm(self) -> None:
        """Снимает ожидание с последней правки."""
        self._pending_since_ms = None

    def cancel(self) -> None:
        """Отменяет ожидающие правки: если сервер всё же их применит, они считаются чужими."""
        self._is_cancelled = self._pending_since_ms is not None
        self._pending_since_ms = None

    def restore(self) -> bool:
        """Принимает отменённую правку, которую сервер всё же применил, если её эхо пришло без версии.

        Returns:
            :obj:`bool`: Была ли последняя правка отменена.
        """
        is_cancelled = self._is_cancelled
        self._is_cancelled = False

        return is_cancelled

    def classify(self, version: StateVersion) -> VersionOrigin:
        """Определяет происхождение версии и запоминает её.

        Args:
            version: Версия от сервера.

        Returns:
            :obj:`yandex_music.ynison._core.versions.VersionOrigin`: Происхождение версии.
        """
        if version.id == '':
            return VersionOrigin.UNVERSIONED

        if any(own.id == version.id for own in self._own):
            return self._classify_own(version)

        if self._forgotten is not None and self._forgotten.contains(version):
            return VersionOrigin.STALE

        if version.id in self._foreign:
            return VersionOrigin.KNOWN

        self._foreign.append(version.id)

        return VersionOrigin.NEW

    def _forget(self, version: StateVersion) -> None:
        if self._forgotten is None or self._forgotten.device_id != version.device_id:
            self._forgotten = _ForgottenVersions(version.device_id, version.timestamp_ms, version.timestamp_ms)
        else:
            self._forgotten.add(version)

    def _classify_own(self, version: StateVersion) -> VersionOrigin:
        if version.id != self._own[-1].id:
            return VersionOrigin.STALE

        if self._is_cancelled:
            self._is_cancelled = False

            return VersionOrigin.NEW

        self.confirm()

        return VersionOrigin.CONFIRMED


class SentStatuses:
    """Помнит недавно отправленные статусы, чтобы узнавать их эхо без версии."""

    def __init__(self) -> None:
        self._statuses: Deque[PlaybackStatus] = deque(maxlen=_MAX_SENT_STATUSES)

    def add(self, status: PlaybackStatus) -> None:
        """Запоминает отправленный статус.

        Args:
            status: Статус в том виде, в котором он ушёл на сервер.
        """
        self._statuses.append(status)
        while status.timestamp_ms - self._statuses[0].timestamp_ms > _SENT_STATUS_TTL_MS:
            _ = self._statuses.popleft()

    def is_latest(self, status: PlaybackStatus) -> bool:
        """Проверяет, совпадает ли статус с последним отправленным.

        Args:
            status: Статус от сервера.

        Returns:
            :obj:`bool`: Совпадают ли статусы.
        """
        return len(self._statuses) > 0 and _is_same_status(self._statuses[-1], status)

    def is_echo(self, status: PlaybackStatus, now_ms: int) -> bool:
        """Проверяет, повторяет ли статус один из отправленных.

        Нужно только для статуса без версии: обычно сервер возвращает отправленную версию, и эхо узнаётся по ней.
        Похожий статус без версии считается своим.
        Последний отправленный статус узнаётся в любое время: сервер возвращает его,
        пока не получит новый.

        Args:
            status: Статус от сервера.
            now_ms: Текущее время в миллисекундах.

        Returns:
            :obj:`bool`: Является ли статус эхом.
        """
        return self.is_latest(status) or any(
            _is_same_status(sent, status)
            for sent in self._statuses
            if now_ms - sent.timestamp_ms <= _SENT_STATUS_TTL_MS
        )

    def clear(self) -> None:
        """Забывает отправленные статусы."""
        self._statuses.clear()


def _is_same_status(sent: PlaybackStatus, received: PlaybackStatus) -> bool:
    return (
        abs(sent.position_ms - received.position_ms) <= _ECHO_TOLERANCE_MS
        and sent.duration_ms == received.duration_ms
        and sent.paused == received.paused
        and sent.speed == received.speed
    )
