"""Сверка своего состояния с состоянием сервера."""

import enum
import logging
from collections import deque
from dataclasses import replace
from typing import Deque, Optional, Tuple

from yandex_music.ynison._core.queue import drop_queued_recommendations, has_recommendation
from yandex_music.ynison._core.versions import (
    SentStatuses,
    VersionLinker,
    VersionOrigin,
    VersionTracker,
    is_linked_version,
)
from yandex_music.ynison._core.window import (
    WINDOW_LIMIT,
    WINDOW_SIZE,
    QueueWindow,
    edit_window,
    make_window,
    merge_window,
)
from yandex_music.ynison.playback import PlaybackStatus, Queue, StateVersion

_QUEUE_PENDING_TTL_MS = 30_000
_STATUS_PENDING_TTL_MS = 5_000
_REPLACED_QUEUE_TTL_MS = 5_000
_SENT_BASES_SIZE = 64

logger = logging.getLogger('yandex_music.ynison')


class Verdict(enum.Enum):
    """Решение о части состояния, пришедшей от сервера.

    Attributes:
        IGNORE: Эхо, повтор или устаревшее состояние.
        ADOPT: Чужое изменение, его нужно принять.
        CONFLICT: Чужое изменение, которое отменило собственную правку.
        LOST: Сервер не применил собственную правку, её нужно отправить снова.
    """

    IGNORE = 'ignore'
    ADOPT = 'adopt'
    CONFLICT = 'conflict'
    LOST = 'lost'


class StateSync:
    """Помнит, что отправлено на сервер, и отличает эхо от чужих изменений."""

    def __init__(self, has_shared_version: bool) -> None:
        """Создаёт пустую историю обмена.

        Args:
            has_shared_version: Одна ли версия у очереди и статуса.
        """
        self.server_status: Optional[PlaybackStatus] = None
        self._has_shared_version = has_shared_version
        self._queue_versions = VersionTracker(_QUEUE_PENDING_TTL_MS)
        self._status_versions = VersionTracker(_STATUS_PENDING_TTL_MS)
        self._sent_statuses = SentStatuses()
        self._received_status: Optional[PlaybackStatus] = None
        self._window: Optional[QueueWindow] = None
        self._replaced_window: Optional[QueueWindow] = None
        self._replaced_until_ms = 0
        self._linker = VersionLinker()
        self._base_id = ''
        self._sent_bases: Deque[Tuple[str, str]] = deque(maxlen=_SENT_BASES_SIZE)

    def register_status(self, status: PlaybackStatus, now_ms: int) -> None:
        """Запоминает статус перед отправкой.

        Args:
            status: Статус с новой версией.
            now_ms: Текущее unix-время в миллисекундах.
        """
        self._remember_status(status, now_ms)
        if self._has_shared_version:
            self._queue_versions.register(status.version, now_ms)

    def register_state(
        self, status: PlaybackStatus, window: QueueWindow, now_ms: int, is_mirrored: bool = False
    ) -> None:
        """Запоминает статус и очередь перед отправкой.

        Args:
            status: Статус с новой версией.
            window: Отправляемая часть очереди с новой версией.
            now_ms: Текущее unix-время в миллисекундах.
            is_mirrored: Отправлены ли те же элементы, что и получены. Тогда исходное состояние не меняется.
        """
        self._remember_status(status, now_ms)
        self._queue_versions.register(window.queue.version, now_ms)

        if self._window is not None and not window.is_same_queue(self._window):
            self._replaced_window = self._window
            self._replaced_until_ms = now_ms + _REPLACED_QUEUE_TTL_MS

        self._window = window.follow(self._window)
        if not is_mirrored and not is_linked_version(window.queue.version, self._base_id):
            self._base_id = window.queue.version.id
        self._sent_bases.append((window.queue.version.id, self._base_id))

    def reset(self) -> None:
        """Отменяет ожидающие правки: состоянием управляет другое устройство.

        Окно остаётся: по нему следующая очередь от сервера сопоставляется с сохранённой полной.
        """
        self._queue_versions.cancel()
        self._status_versions.cancel()
        self._sent_statuses.clear()
        self._received_status = None
        self._replaced_window = None

    @property
    def window_indices(self) -> Optional[Tuple[int, ...]]:
        """Возвращает индексы полной очереди, которые видит сервер.

        Returns:
            :obj:`tuple` из :obj:`int`, optional: Индексы по возрастанию или :obj:`None`, если видна вся очередь.
        """
        return self._window.indices if self._window is not None else None

    def make_window(self, queue: Queue, is_player: bool) -> QueueWindow:
        """Выбирает часть очереди для отправки.

        Args:
            queue: Полная очередь с новой версией.
            is_player: Играет ли звук это устройство. Пульт сохраняет окно, которое получил, и добавляет
                в версию ссылку на него.

        Returns:
            :obj:`yandex_music.ynison._core.window.QueueWindow`: Окно с версией для отправки.
        """
        preview_size = 1 if has_recommendation(queue) else 0
        if not is_player and self._window is not None:
            window = edit_window(queue, self._window, WINDOW_LIMIT - preview_size)
            if window is not None:
                version = self._linker.link(queue.version, self._base_id)

                return replace(window, queue=replace(window.queue, version=version))

        return make_window(queue, WINDOW_SIZE - preview_size)

    def has_pending(self, now_ms: int) -> bool:
        """Проверяет, ждут ли собственные правки подтверждения.

        Args:
            now_ms: Текущее unix-время в миллисекундах.

        Returns:
            :obj:`bool`: Есть ли неподтверждённые правки.
        """
        return self._queue_versions.has_pending(now_ms) or self._status_versions.has_pending(now_ms)

    def judge_queue(self, current: Queue, incoming: Queue, now_ms: int, is_player: bool) -> Verdict:
        """Решает, что делать с очередью от сервера.

        Правка прежней очереди, которую пульт отправил до замены, теряет смысл: она не принимается,
        а новая очередь отправляется снова. Так же отбрасывается повторный запуск прежней очереди
        в первые секунды после замены: по присланной очереди его не отличить от опоздавшей правки.

        Args:
            current: Текущая очередь.
            incoming: Очередь от сервера.
            now_ms: Текущее unix-время в миллисекундах.
            is_player: Играет ли звук это устройство.

        Returns:
            :obj:`yandex_music.ynison._core.sync.Verdict`: Решение.
        """
        sent = self._window.queue if self._window is not None else current
        is_same = incoming in (sent, current)

        verdict = self._judge(self._queue_versions, current.version, incoming.version, now_ms, is_player, is_same)
        is_accepted = verdict in (Verdict.ADOPT, Verdict.CONFLICT)

        if is_player and is_accepted and self._is_edit_of_replaced(incoming, now_ms):
            logger.debug('Ynison: правка прежней очереди отброшена')

            return Verdict.LOST

        return verdict

    def judge_status(self, current: PlaybackStatus, incoming: PlaybackStatus, now_ms: int, is_player: bool) -> Verdict:
        """Решает, что делать со статусом от сервера.

        Сервер возвращает статус с отправленной версией, но узнаётся и эхо без неё. Эхо последней правки,
        отменённой чужим изменением, принимается: сервер применил её позже.

        Args:
            current: Текущий статус.
            incoming: Статус от сервера.
            now_ms: Текущее unix-время в миллисекундах.
            is_player: Играет ли звук это устройство.

        Returns:
            :obj:`yandex_music.ynison._core.sync.Verdict`: Решение.
        """
        is_unversioned = incoming.version.id == ''
        is_echo = is_unversioned and self._sent_statuses.is_echo(incoming, now_ms)
        is_repeat = self._received_status is not None and _is_repeat(self._received_status, incoming)
        self._received_status = incoming

        if is_unversioned and self._sent_statuses.is_latest(incoming):
            if self._status_versions.restore():
                self.server_status = incoming

                return Verdict.ADOPT
            self._status_versions.confirm()

        verdict = self._judge(
            self._status_versions,
            current.version,
            incoming.version,
            now_ms,
            is_player,
            is_same=is_echo or is_repeat,
        )
        if verdict in (Verdict.ADOPT, Verdict.CONFLICT):
            self.server_status = incoming

        return verdict

    def merge_queue(self, current: Queue, incoming: Queue) -> Queue:
        """Переносит чужую правку на полную очередь.

        Args:
            current: Текущая полная очередь.
            incoming: Очередь от сервера.

        Returns:
            :obj:`yandex_music.ynison.playback.Queue`: Очередь после правки.
        """
        self._base_id = dict(self._sent_bases).get(incoming.version.id, incoming.version.id)
        if self._window is None:
            self._window = QueueWindow(incoming, tuple(range(len(incoming.items))))

            return incoming

        merged, self._window = merge_window(current, self._window, incoming)

        return drop_queued_recommendations(merged)

    def _is_edit_of_replaced(self, incoming: Queue, now_ms: int) -> bool:
        if self._replaced_window is None or now_ms >= self._replaced_until_ms:
            return False
        if self._window is not None and self._window.is_edited_by(incoming):
            return False

        return self._replaced_window.is_edited_by(incoming)

    def _remember_status(self, status: PlaybackStatus, now_ms: int) -> None:
        self._status_versions.register(status.version, now_ms)
        self._sent_statuses.add(status)
        self.server_status = status

    def _judge(
        self,
        versions: VersionTracker,
        current: StateVersion,
        incoming: StateVersion,
        now_ms: int,
        is_player: bool,
        is_same: bool,
    ) -> Verdict:
        has_pending = versions.has_pending(now_ms)
        origin = versions.classify(incoming)

        if origin is VersionOrigin.NEW:
            if not has_pending:
                return Verdict.ADOPT
            versions.cancel()

            return Verdict.CONFLICT

        if origin in (VersionOrigin.CONFIRMED, VersionOrigin.STALE) or has_pending:
            return Verdict.IGNORE

        if origin is VersionOrigin.UNVERSIONED:
            return Verdict.IGNORE if is_same else Verdict.ADOPT

        if incoming.id == current.id:
            return Verdict.IGNORE

        return Verdict.LOST if is_player else Verdict.ADOPT


def _is_repeat(previous: PlaybackStatus, incoming: PlaybackStatus) -> bool:
    if incoming.version.id != '':
        return False

    if previous.raw is not None and incoming.raw is not None:
        return previous.raw == incoming.raw

    return (previous.position_ms, previous.duration_ms, previous.paused, previous.speed) == (
        incoming.position_ms,
        incoming.duration_ms,
        incoming.paused,
        incoming.speed,
    )
