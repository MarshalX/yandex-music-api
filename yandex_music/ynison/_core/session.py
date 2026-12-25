"""Автомат сессии Ynison: роль плеера и пульта без ввода-вывода."""

import logging
import random
from collections import deque
from dataclasses import replace
from typing import Callable, Deque, FrozenSet, List, Optional, Sequence, Tuple

from yandex_music.exceptions import (
    YnisonConflictError,
    YnisonConnectionClosedError,
    YnisonError,
    YnisonNoActiveDeviceError,
    YnisonQueueBoundaryError,
    YnisonServerError,
    YnisonTimeoutError,
    YnisonUnsupportedError,
)
from yandex_music.ynison import messages
from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.calls import Call, CallKind
from yandex_music.ynison._core.commands import (
    Command,
    CommandContext,
    NextTrackCommand,
    PauseCommand,
    PlayCommand,
    PlayIndexCommand,
    PlayQueueCommand,
    ReportKind,
    SeekCommand,
    StartCommand,
    Transition,
)
from yandex_music.ynison._core.commands.status import freeze_status, limit_status, restart_status
from yandex_music.ynison._core.events import SessionEvents
from yandex_music.ynison._core.goal import Goal, GoalKind
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._core.sent_action import SentAction
from yandex_music.ynison._core.sent_actions import SentActions
from yandex_music.ynison._core.sync import StateSync, Verdict
from yandex_music.ynison._core.versions import VersionOrigin, VersionTracker
from yandex_music.ynison._core.window import cut_window
from yandex_music.ynison._core.window_history import WindowHistory
from yandex_music.ynison._core.window_index import expand_command, narrow_command
from yandex_music.ynison._protocol.base import Payload, ProtocolAdapter
from yandex_music.ynison._protocol.device_snapshot import DeviceSnapshot
from yandex_music.ynison._protocol.interception import Interception
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison.playback import (
    Capability,
    ConnectionState,
    ConnectionType,
    DeviceProfile,
    ItemType,
    PlaybackDevice,
    PlaybackState,
    PlaybackStatus,
    PlayerHandler,
    PlayerSettings,
    Queue,
    QueueItem,
    QueueType,
    StateVersion,
)

logger = logging.getLogger('yandex_music.ynison')

_MAX_EXTENSION_DELAY_SEC = 30
_EXTENSION_TIMEOUT_MS = 300_000

_PROGRESS_TOLERANCE_MS = 2000
_SEEK_TOLERANCE_MS = 500
_TAKEOVER_TIMEOUT_MS = 10_000
_ACTIVITY_TIMEOUT_MS = 5000
_VOLUME_ECHO_TTL_MS = 5000
_VOLUME_PENDING_TTL_MS = 5000
_DELIVERY_TTL_MS = 5000
_INVALID_ARGUMENT_CODE = 3
_BAD_REQUEST_CODE = 400
_REJECTED_STATE_COUNT = 2
_REJECTED_STATUS_COUNT = 3
_VOLUME_PRECISION = 1e-4
_VOLUME_HISTORY_SIZE = 16

_CONNECTION_CAPABILITIES = {
    ConnectionType.PRIVATE_GROUP: Capability.PRIVATE_GROUP,
    ConnectionType.SPECTATOR: Capability.SPECTATOR,
}


class PlayerSession:
    """Хранит состояние воспроизведения и решает, что отправить серверу и что вызвать в приложении.

    Методы не блокируют и не бросают сетевых ошибок. Оболочка вызывает их по одному, отправляет
    :attr:`SessionOutput.payloads` в том же порядке и выполняет :attr:`SessionOutput.calls`.
    """

    def __init__(
        self,
        adapter: ProtocolAdapter,
        device_id: str,
        profile: DeviceProfile,
        events: SessionEvents,
        handler: Optional[PlayerHandler] = None,
        settings: Optional[PlayerSettings] = None,
        has_queue_provider: bool = False,
        clock: Callable[[], int] = messages.get_timestamp,
        rng: Optional[random.Random] = None,
    ) -> None:
        """Создаёт сессию без подключения.

        Args:
            adapter: Адаптер протокола.
            device_id: Идентификатор своего устройства.
            profile: Описание своего устройства.
            events: Слушатели событий.
            handler: Плеер приложения. :obj:`None` для пульта.
            settings: Настройки поведения плеера.
            has_queue_provider: Умеет ли оболочка собирать и продолжать очереди.
            clock: Источник unix-времени в миллисекундах.
            rng: Источник случайности для перемешивания.

        Raises:
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если протокол не умеет заданный тип подключения.
        """
        if not supports_connection(adapter, profile):
            raise YnisonUnsupportedError(f'Протокол не поддерживает подключение {profile.connection_type.value}')

        self._adapter = adapter
        self._device_id = device_id
        self._profile = profile
        self._events = events
        self._handler = handler
        self._settings = settings if settings is not None else PlayerSettings()
        self._has_queue_provider = has_queue_provider
        self._clock = clock
        self._rng = rng if rng is not None else random.Random()  # noqa: S311

        self._state = PlaybackState()
        self._sync = StateSync(adapter.has_shared_version)
        self._revision = ''
        self._window_history = WindowHistory()
        self._sent_actions = SentActions()
        self._rejected_actions: List[SentAction] = []
        self._action_ms = 0

        self._is_running = False
        self._is_ready = False
        self._is_active = False
        self._goal: Optional[Goal] = None
        self._held_output = SessionOutput()
        self._takeover_generation: Optional[int] = None
        self._is_resuming = False
        self._rejection_count = 0
        self._is_rejected = False
        self._restored_at_ms: Optional[int] = None
        self._refused_queue: Optional[Queue] = None
        self._has_unsent_edits = False
        self._reported_connection = ConnectionState.DISCONNECTED
        self._volume_versions = VersionTracker(_VOLUME_PENDING_TTL_MS)
        self._handler_speed = 1.0

        self._volume = profile.volume
        self._volume_version = StateVersion()
        self._sent_volumes: Deque[Tuple[int, float]] = deque(maxlen=_VOLUME_HISTORY_SIZE)

        self._loading: Optional[Call] = None
        self._error_count = 0
        self._extending: Optional[Queue] = None
        self._waiting_advance: Optional[NextTrackCommand] = None
        self._paused_advance: Optional[NextTrackCommand] = None
        self._extension_failures = 0
        self._starved_at_ms: Optional[int] = None

    @property
    def state(self) -> PlaybackState:
        """Текущее состояние воспроизведения."""
        return self._state

    @property
    def capabilities(self) -> FrozenSet[Capability]:
        """Действия, которые поддерживает протокол."""
        return self._adapter.capabilities

    @property
    def is_active(self) -> bool:
        """Играет ли звук это устройство. Сохраняется на время обрыва связи."""
        return self._is_active

    @property
    def can_release(self) -> bool:
        """Есть ли что отдавать: устройство активно или уже попросило активность."""
        return self._is_active or (self._has_goal(GoalKind.TAKE) and not self._is_goal_expired())

    @property
    def is_releasing(self) -> bool:
        """Ждёт ли устройство, что сервер снимет с него активность."""
        return self._has_goal(GoalKind.RELEASE) and not self._is_goal_expired()

    @property
    def takeover_generation(self) -> Optional[int]:
        """Поколение очереди, запущенной после ожидания активности. Чужой заменой оно не считается."""
        return self._takeover_generation

    @property
    def is_ready(self) -> bool:
        """Получено ли состояние после последнего подключения."""
        return self._is_ready

    @property
    def volume(self) -> float:
        """Громкость своего устройства."""
        return self._volume

    @property
    def connection_state(self) -> ConnectionState:
        """Состояние подключения. Меняется после того, как собраны события перехода."""
        return self._reported_connection

    def replace_adapter(self, adapter: ProtocolAdapter, rejected_rid: str = '') -> None:
        """Меняет версию протокола между подключениями. Очередь и активность сохраняются.

        Действие, которое сервер не применил, и все отправленные после него повторяются
        после первого состояния по новому протоколу. Если неприменённое действие неизвестно,
        о каждом действии без ответа сервера сообщает ошибка.

        Args:
            adapter: Новый адаптер протокола.
            rejected_rid: Идентификатор неприменённого запроса. Пустая строка, если неизвестен.
        """
        repeated = self._sent_actions.find(rejected_rid)
        actions = repeated if repeated is not None else self._sent_actions.get_unanswered(self._clock())
        for action in actions:
            if repeated is None:
                action.repeat = _report_unknown_result
            if not action.is_takeover:
                self._rejected_actions.append(action)

        self._sent_actions.clear()
        self._rejection_count = 0
        self._adapter = adapter
        self._sync = StateSync(adapter.has_shared_version)
        self._revision = ''
        self._window_history.clear()
        self._volume_version = StateVersion()
        self._sent_volumes.clear()
        self._volume_versions = VersionTracker(_VOLUME_PENDING_TTL_MS)
        self._state = replace(
            self._state,
            status=replace(self._state.status, version=StateVersion()),
            queue=replace(self._state.queue, version=StateVersion()),
        )

    def start(self) -> SessionOutput:
        """Начинает работу: оболочка запустила цикл подключения.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        self._rejection_count = 0
        self._is_running = True
        self._emit_connection(output)

        return output

    def connect(self) -> List[Payload]:
        """Собирает сообщения, которые отправляются сразу после подключения.

        Активное устройство отправляет своё состояние, остальные пустое. Если сервер отверг состояние
        активного устройства, оно подключается с пустым, а активность и очередь возвращает отдельными запросами.

        Returns:
            :obj:`list`: Сообщения серверу.
        """
        now_ms = self._clock()
        state = None
        self._has_unsent_edits = self._has_unsent_edits and self._rejection_count > 0
        self._sent_actions.clear()
        self._is_rejected = False
        self._restored_at_ms = None
        self._refused_queue = None
        self._is_resuming = self._is_active
        is_active = self._is_active and self._rejection_count == 0

        if is_active:
            state = self._stamp_state(now_ms)
        else:
            self._sync.reset()
        if self._profile.volume_steps > 0:
            self._stamp_volume(now_ms)

        device = DeviceSnapshot(
            id=self._device_id,
            profile=self._profile,
            volume=self._volume,
            volume_version=self._volume_version,
            is_active=is_active,
        )
        payloads = [self._adapter.encode_connect(device, state, self._action_ms if is_active else 0)]

        if self._settings.mute_events_if_passive and not self._is_active:
            payloads.append(self._encode_mute(now_ms))

        return payloads

    def lose_connection(self) -> SessionOutput:
        """Отмечает обрыв связи. Активное устройство продолжает играть.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        if self._is_ready and not self._is_rejected:
            self._rejection_count = 0
        self._is_ready = False
        self._is_resuming = False
        self._suspend_goal()
        self._held_output.payloads.clear()
        self._emit_connection(output)

        return output

    def stop(self, is_resumable: bool) -> SessionOutput:
        """Завершает работу: цикл подключения остановлен.

        Args:
            is_resumable: Продолжит ли устройство играть до следующего подключения.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        self._is_running = False
        self._is_ready = False
        is_releasing = self._has_goal(GoalKind.RELEASE)
        self._goal = None
        self._rejected_actions = []
        self._sent_actions.clear()
        self._held_output = SessionOutput()
        self._extending = None
        self._forget_advance()

        if self._is_active and (is_releasing or not is_resumable):
            self._deactivate(output)

        self._emit_connection(output)

        return output

    def receive(self, update: ServerUpdate) -> SessionOutput:
        """Применяет фрейм сервера.

        Args:
            update: Разобранный фрейм.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        now_ms = self._clock()
        output = self.take_held_output()
        previous = self._state
        was_active = self._is_active
        is_resuming = self._is_resuming
        is_restoring = is_resuming and self._rejection_count > 0

        if self._is_ready and update.status is not None and update.sent_position_ms is not None:
            update = replace(update, status=replace(update.status, position_ms=update.sent_position_ms))
        is_first = not self._is_ready
        self._is_ready = True
        self._sent_actions.confirm(update.rid)

        is_expired = self._is_goal_expired(update.rid)
        settled = self._settle_goal(update, is_expired)
        if settled is not None and is_expired and settled.has_seen_device and not update.has_active_device:
            update = replace(update, has_active_device=True, active_device_id=settled.seen_device_id)
        active_device_id = self._resolve_active_device(update, settled, output)
        self._is_active = self._can_play() and active_device_id == self._device_id
        self._state = replace(
            previous,
            devices=self._merge_devices(update),
            active_device_id=active_device_id,
        )

        if was_active and not self._is_active:
            self._deactivate(output)

        if not was_active or not self._is_active:
            self._receive_as_remote(update, now_ms, output, is_first=is_first and not was_active)
        elif is_restoring:
            self._skip_state(update, now_ms)
            self._has_unsent_edits = self._has_unsent_edits or self._rejection_count < _REJECTED_STATE_COUNT
        elif not update.is_handover:
            self._receive_as_player(update, now_ms, output)

        start = self._get_pending_start(settled)
        if self._is_active and not was_active:
            self._activate(now_ms, output, settled, is_starting=start is not None)

        self._publish_unsent(update, is_resuming and was_active, now_ms, output)

        self._receive_volume(update, now_ms, output)
        self._emit_changes(previous, now_ms, output)
        self._emit_connection(output)

        self._pursue_goal(settled, start, update, output)
        if settled is not None and is_expired and start is None:
            self._report_no_answer(settled, output)
        if update.command is not None and self._is_active:
            self._receive_command(update.command, update.expected_revision, now_ms, output)
        self._repeat_postponed(output)

        return output

    def execute(self, command: Command, expected: Optional[Queue] = None) -> SessionOutput:
        """Выполняет команду пользователя: сам, если устройство активно, иначе как пульт.

        Args:
            command: Команда.
            expected: Очередь, для которой пользователь выбрал команду.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.

        Raises:
            :class:`yandex_music.exceptions.YnisonConflictError`: Если очередь уже другая.
            :class:`yandex_music.exceptions.YnisonError`: Если команду нельзя выполнить.
        """
        self._check_expected(command, expected)

        if not self._is_ready and not self._is_active:
            raise YnisonConnectionClosedError('Нет связи с Ynison, команда не отправлена')

        output, expired = self._expire_goal()
        try:
            self._execute(command, expired, output)
        except YnisonError:
            self._held_output = output
            raise

        return output

    def _execute(self, command: Command, expired: Optional[GoalKind], output: SessionOutput) -> None:
        is_start = isinstance(command, (StartCommand, PlayQueueCommand))
        is_releasing = self._is_active and self._has_goal(GoalKind.RELEASE)
        is_unanswered = self._is_active and expired is GoalKind.RELEASE
        if is_releasing and isinstance(command, (PauseCommand, PlayCommand)):
            return
        if (is_releasing or is_unanswered) and isinstance(command, PlayQueueCommand):
            self._retake(output)

        if self._is_active:
            self._run_as_player(command, output)
        elif self._can_take_over() and is_start:
            self._take_over(command, output)
        elif self._is_waiting_start() and isinstance(command, (PauseCommand, PlayCommand)):
            self._change_start(command, output)
        else:
            self._run_as_remote(command, output)

        if not self._is_active:
            queue = self._state.queue
            is_takeover = self._goal is not None and self._goal.command is command
            self._remember_action(output, lambda: self._repeat_command(command, queue), is_takeover)

    def take_held_output(self) -> SessionOutput:
        """Забирает действия, накопленные до того, как команда завершилась исключением.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки. Выполните их раньше
                действий следующего вызова.
        """
        output = self._held_output
        self._held_output = SessionOutput()

        return output

    def abandon(self, output: SessionOutput) -> bool:
        """Отменяет действие, которое не удалось отправить.

        Активное устройство, которое не смогло отдать активность, продолжает играть как раньше.

        Args:
            output: Результат перехода, сообщения которого не ушли на сервер.

        Returns:
            :obj:`bool`: :obj:`True`, если действие уже не будет выполнено. :obj:`False`, если оно
                уже повторено или выполнится после переподключения, поэтому об ошибке сообщать нельзя.
        """
        goal = output.goal
        action = output.action
        is_kept = goal is not None and goal.kind is GoalKind.RELEASE and output.undo is None
        is_repeated = (goal is not None and goal.is_repeated) or (action is not None and action.is_repeated)
        if is_kept or is_repeated:
            return False

        if goal is not None and goal is self._goal:
            self._goal = None
        if action is not None:
            action.is_cancelled = True
        if output.undo is not None:
            output.undo()
            output.calls.clear()

        return True

    def get_unanswered_count(self) -> int:
        """Считает команды, результат которых останется неизвестен после обрыва связи.

        Вызывайте до следующего подключения. Активное устройство отправит своё состояние заново,
        а команда, ждущая активности, повторится, поэтому они не считаются. Если сервер отвечает
        не на все запросы, команды старше 5 секунд считаются доставленными: когда соединение зависло
        без обрыва, число будет занижено.

        Returns:
            :obj:`int`: Количество команд без ответа сервера.
        """
        if self._is_active:
            return 0

        return sum(not action.is_takeover for action in self._sent_actions.get_unanswered(self._clock()))

    def has_pending_edits(self) -> bool:
        """Проверяет, ждут ли собственные правки подтверждения сервера.

        Returns:
            :obj:`bool`: Есть ли неподтверждённые правки.
        """
        return self._sync.has_pending(self._clock())

    def mirror(
        self,
        command: Command,
        status_version: Optional[StateVersion] = None,
        queue_version: Optional[StateVersion] = None,
        rid: str = '',
    ) -> SessionOutput:
        """Применяет к своему состоянию команду, которую оболочка уже отправила сама.

        Args:
            command: Отправленная команда.
            status_version: Версия отправленного статуса.
            queue_version: Версия отправленной очереди. :obj:`None`, если отправлен только статус.
            rid: Идентификатор отправленного запроса.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        previous = self._state
        now_ms = self._clock()
        if rid != '':
            self._sent_actions.add(SentAction({rid}, lambda: self._repeat_command(command, previous.queue)))

        try:
            self._state = command.apply(previous, self._make_context(now_ms)).state
        except YnisonError as e:
            logger.debug('Ynison: команда %r не отражена в локальном состоянии: %r', command, e)

            return output

        if status_version is not None:
            self._register_mirrored(status_version, queue_version, now_ms)
        self._emit_changes(previous, now_ms, output)

        return output

    def _register_mirrored(
        self, status_version: StateVersion, queue_version: Optional[StateVersion], now_ms: int
    ) -> None:
        status = replace(freeze_status(self._state.status, now_ms), version=status_version)
        self._state = replace(self._state, status=status)

        if queue_version is None:
            self._sync.register_status(limit_status(status), now_ms)
        else:
            queue = replace(self._state.queue, version=queue_version)
            self._state = replace(self._state, queue=queue)
            seen = set(self._get_window_indices(queue))
            visible = [index for index in queue_ops.get_play_order(queue) if index in seen]
            self._sync.register_state(limit_status(status), cut_window(queue, visible), now_ms, is_mirrored=True)

        self._set_revision(status_version.id, self._state.queue)

    def reject_edits(self, error: Optional[YnisonError] = None) -> None:
        """Забывает неподтверждённые правки пульта: сервер ответил ошибкой.

        Если сервер отверг состояние, с которым подключалось активное устройство, следующее подключение пойдёт
        без него, а состояние уйдёт отдельным запросом. Если сервер отверг и его, отправляется только статус,
        а локальная очередь ждёт следующей правки. Очередь, которую сервер прислал при подключении, её
        не заменяет, но чужие пауза, перемотка и новая очередь принимаются. Правка, отправленная в момент
        такого отказа, теряется на сервере до следующей правки очереди.

        Для :attr:`ConnectionType.PRIVATE_GROUP` защита неполная: устройство подключится активным с пустой
        очередью, и после второго отказа она останется на сервере пустой до следующей правки очереди.

        Ошибка разбора фрейма ожидающий запрос активности не отменяет: сервер его не отвергал.

        Args:
            error: Ошибка сервера или разбора фрейма.
        """
        is_starting = self._has_goal(GoalKind.TAKE)
        if is_starting and error is not None and not isinstance(error, YnisonServerError):
            return
        if is_starting:
            self._goal = None

        if not self._is_active:
            self._sync.reset()
        elif isinstance(error, YnisonServerError) and (
            error.grpc_code == _INVALID_ARGUMENT_CODE or error.http_code == _BAD_REQUEST_CODE
        ):
            self._count_rejection()

    def remember_volume(self, volume: float, device_id: str, rid: str) -> None:
        """Записывает в журнал запрос громкости, который оболочка отправила сама.

        Args:
            volume: Громкость.
            device_id: Идентификатор устройства.
            rid: Идентификатор отправленного запроса.
        """
        self._sent_actions.add(SentAction({rid}, lambda: self.set_volume(volume, device_id)))

    def activate(self) -> SessionOutput:
        """Просит сервер сделать это устройство активным.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.

        Raises:
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если устройство не может играть звук.
        """
        if not self._can_play():
            raise YnisonUnsupportedError('Устройство подключено как пульт и не может играть звук')

        output, expired = self._expire_goal()
        if self._is_active and (expired is GoalKind.RELEASE or self._has_goal(GoalKind.RELEASE)):
            self._retake(output)
        elif not self._is_active and not self._has_goal(GoalKind.TAKE):
            self._request_activity(GoalKind.TAKE, output)
            self._remember_action(output, self.activate)

        return output

    def release(self) -> SessionOutput:
        """Ставит воспроизведение на паузу и отдаёт активность.

        Очередь, запущенная до ответа сервера, оставит активность за устройством. Если устройство ещё ждёт
        активности, запуск отменяется, а полученная активность сразу отдаётся. Если связь оборвалась раньше
        ответа, активность отдаётся после переподключения.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output, expired = self._expire_goal()
        if self._has_goal(GoalKind.RELEASE):
            return output
        if not self._is_active:
            is_unanswered = expired is not None and self._state.active_device_id is None
            if is_unanswered or self._has_goal(GoalKind.TAKE):
                self._cancel_start(output)

            return output

        output.undo = self._make_undo()
        if self._state.current_item is not None and not self._state.status.paused:
            self._run_as_player(PauseCommand(), output)

        self._request_activity(GoalKind.RELEASE, output)
        if not self._is_ready:
            self._deactivate(output)

        return output

    def transfer_to(self, device_id: str) -> SessionOutput:
        """Передаёт воспроизведение другому устройству.

        Args:
            device_id: Идентификатор устройства.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если устройства нет в сессии или оно не играет звук.
        """
        if device_id == self._device_id:
            return self.activate()

        device = self._state.get_device(device_id)
        if device is None or device.is_offline:
            raise YnisonError(f'Устройство {device_id} не подключено к Ynison')
        if not device.can_be_player:
            raise YnisonUnsupportedError(f'Устройство {device.title} не может играть звук')

        output = SessionOutput()
        now_ms = self._clock()
        if self._is_active:
            self._publish(ReportKind.STATUS, now_ms, output)
        self._goal = None
        output.payloads.append(self._adapter.encode_active_device(device_id, now_ms))
        self._remember_action(output, lambda: self.transfer_to(device_id))

        return output

    def set_volume(self, volume: float, device_id: Optional[str] = None) -> SessionOutput:
        """Меняет громкость своего или чужого устройства.

        Args:
            volume: Громкость. Значение вне диапазона от `0.0` до `1.0` обрезается.
            device_id: Идентификатор устройства. По умолчанию активное.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если устройство не указано
                и активного нет.
        """
        output = SessionOutput()
        now_ms = self._clock()
        volume = _limit_volume(volume)
        target = device_id if device_id is not None else self._state.active_device_id

        if target is None:
            raise YnisonNoActiveDeviceError('Нет активного устройства для изменения громкости')

        if target == self._device_id:
            self._publish_volume(volume, now_ms, output)
            self._call_volume(output)
        else:
            version = self._adapter.new_version(self._device_id, now_ms)
            output.payloads.append(self._adapter.encode_volume(target, volume, version, now_ms))
            self._mirror_volume(target, volume, now_ms, output)
            self._remember_action(output, lambda: self.set_volume(volume, target))

        return output

    def report_progress(self, position_ms: int, duration_ms: int) -> SessionOutput:
        """Принимает позицию от плеера. На сервер уходит, только если он ожидает другую.

        Args:
            position_ms: Позиция в миллисекундах.
            duration_ms: Длительность в миллисекундах. `0`, если неизвестна.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        item = self._state.current_item
        if not self._is_active or self._loading is not None or item is None:
            return output

        now_ms = self._clock()
        previous = self._state
        self._state = replace(previous, status=_measure(previous.status, item, position_ms, duration_ms, now_ms))
        self._events.measured.notify((previous, self._state))

        if position_ms > 0:
            self._error_count = 0
        if self._is_progress_expected(self._state.status, item, now_ms):
            return output

        self._publish(ReportKind.STATUS, now_ms, output)

        return output

    def report_paused(self, paused: bool, position_ms: Optional[int] = None) -> SessionOutput:
        """Принимает паузу или продолжение, начатые на самом устройстве.

        Args:
            paused: Стоит ли воспроизведение на паузе.
            position_ms: Позиция в миллисекундах. По умолчанию вычисляется.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        previous = self._state
        if not self._is_active or previous.current_item is None or previous.status.paused == paused:
            return output

        if paused:
            self._pause_advance()
        elif self._resume_advance(output):
            return output

        now_ms = self._clock()
        status = freeze_status(previous.status, now_ms)
        if position_ms is not None:
            status = _measure(status, previous.current_item, position_ms, status.duration_ms, now_ms)

        self._state = replace(previous, status=replace(status, paused=paused))
        self._action_ms = now_ms
        self._publish(ReportKind.STATUS, now_ms, output)
        self._emit_changes(previous, now_ms, output)

        return output

    def report_finished(self, item: Optional[QueueItem] = None) -> SessionOutput:
        """Принимает конец текущего элемента и выбирает следующий.

        Args:
            item: Доигравший элемент. :obj:`None` означает текущий.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        if item is not None and not queue_ops.is_same_item(self._state.current_item, item):
            return output

        if self._is_active and self._loading is None and self._state.current_item is not None:
            self._error_count = 0
            self._events.finished.notify(self._state)
            self._advance(NextTrackCommand(is_natural=True), output)

        return output

    def report_error(self, item: QueueItem, error: BaseException) -> SessionOutput:
        """Принимает ошибку воспроизведения и пропускает элемент.

        Args:
            item: Элемент, который не удалось воспроизвести.
            error: Причина.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        failure = YnisonError(f'Не удалось воспроизвести {item.id}: {error!r}')
        failure.__cause__ = error
        self._emit_error(failure, output)

        if not self._is_active or not queue_ops.is_same_item(self._state.current_item, item):
            return output

        self._error_count += 1
        if self._error_count > self._settings.max_consecutive_errors:
            self._finish_queue(output, is_starved=False)
            self._call_stop(output)
        else:
            self._advance(NextTrackCommand(), output)

        return output

    def report_volume(self, volume: float) -> SessionOutput:
        """Принимает громкость, изменённую на самом устройстве.

        Args:
            volume: Громкость от `0.0` до `1.0`.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        volume = _limit_volume(volume)
        steps = self._profile.volume_steps
        tolerance = 0.5 / steps if steps > 0 else _VOLUME_PRECISION

        if abs(volume - self._volume) > tolerance:
            self._publish_volume(volume, self._clock(), output)

        return output

    def report_track_info(self, item: QueueItem, title: str, cover_url: Optional[str]) -> SessionOutput:
        """Принимает название и обложку текущего трека, если их не было.

        Args:
            item: Трек, для которого они получены.
            title: Название.
            cover_url: Ссылка на обложку.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        previous = self._state
        if not self._is_active or not queue_ops.is_same_item(previous.current_item, item):
            return output

        queue = queue_ops.describe_current(previous.queue, title, cover_url)
        if queue is previous.queue:
            return output

        now_ms = self._clock()
        self._state = replace(previous, queue=queue)
        self._publish(ReportKind.STATE, now_ms, output)
        self._emit_changes(previous, now_ms, output)

        return output

    def finish_call(self, call: Call) -> None:
        """Отмечает, что приложение выполнило вызов.

        Args:
            call: Выполненный вызов.
        """
        if self._loading is call:
            self._loading = None

    def fail_call(self, call: Call, error: BaseException) -> SessionOutput:
        """Отмечает, что вызов приложения завершился исключением.

        Args:
            call: Вызов.
            error: Исключение.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        is_current = self._loading is call
        self.finish_call(call)

        if call.kind in (CallKind.EVENT, CallKind.LOAD):
            return self.report_error(call.item, error) if is_current and call.item is not None else SessionOutput()

        failure = YnisonError(f'Плеер не выполнил {call.kind.value}: {error!r}')
        failure.__cause__ = error

        return self.emit_error(failure)

    def extend_queue(self, requested: Queue, items: Sequence[QueueItem]) -> SessionOutput:
        """Применяет рекомендации, полученные приложением.

        Args:
            requested: Очередь, для которой они запрошены.
            items: Рекомендации. Пустой список означает, что продолжения нет.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        if self._extending is None or self._extending.generation != requested.generation:
            logger.debug('Ynison: рекомендации отброшены, они уже не нужны')

            return output

        waiting = self._waiting_advance
        self._extending = None
        self._waiting_advance = None
        self._extension_failures = 0

        if not self._is_active:
            return output
        if requested.generation != self._state.queue.generation:
            logger.debug('Ynison: рекомендации отброшены, очередь уже другая')
            if waiting is not None:
                self._advance(waiting, output)

            return output

        previous = self._state
        is_finished = waiting is not None or self._starved_at_ms is not None
        self._state = replace(previous, queue=queue_ops.add_recommendations(previous.queue, items, is_finished))
        has_items = queue_ops.has_recommendation(self._state.queue)

        has_next = has_items or queue_ops.find_neighbour(self._state.queue, 1) is not None

        if self._resume_starved(output):
            return output

        if waiting is not None and has_next:
            self._advance(waiting, output)
        elif waiting is not None:
            self._finish_queue(output, is_starved=True)
        elif has_items:
            now_ms = self._clock()
            self._publish(ReportKind.STATE, now_ms, output)
            self._emit_changes(previous, now_ms, output)

        return output

    def needs_extension(self, requested: Queue) -> bool:
        """Проверяет, что запрошенные рекомендации ещё нужны.

        Args:
            requested: Очередь, для которой они запрошены.

        Returns:
            :obj:`bool`: :obj:`False`, если очередь уже другая или устройство больше не играет.
        """
        if self._extending is None or not self._is_active:
            return False

        return self._extending.generation == requested.generation == self._state.queue.generation

    def fail_extension(self, requested: Queue) -> SessionOutput:
        """Отмечает, что рекомендации не получены из-за сети, и назначает повтор.

        Пауза между повторами растёт. Повторы прекращаются, если трек поставили на паузу или если
        воспроизведение стоит без новых треков дольше пяти минут.

        Args:
            requested: Очередь, для которой они запрошены.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        if not self.needs_extension(requested):
            return self.extend_queue(requested, ())

        output = SessionOutput()
        if self._waiting_advance is not None:
            self._waiting_advance = None
            self._finish_queue(output, is_starved=True)

        starved_at_ms = self._starved_at_ms
        is_paused = self._state.status.paused and starved_at_ms is None
        is_expired = starved_at_ms is not None and self._clock() - starved_at_ms >= _EXTENSION_TIMEOUT_MS
        if is_paused or is_expired:
            self._extending = None
            self._extension_failures = 0

            return output

        output.extend = requested
        output.extend_delay_sec = min(2**self._extension_failures, _MAX_EXTENSION_DELAY_SEC)
        self._extension_failures += 1

        return output

    def emit_error(self, error: YnisonError) -> SessionOutput:
        """Сообщает слушателям об ошибке.

        Args:
            error: Ошибка.

        Returns:
            :obj:`yandex_music.ynison._core.output.SessionOutput`: Действия оболочки.
        """
        output = SessionOutput()
        self._emit_error(error, output)

        return output

    def _has_goal(self, kind: GoalKind) -> bool:
        return self._goal is not None and self._goal.kind is kind

    def _is_goal_expired(self, rid: str = '') -> bool:
        goal = self._goal

        return goal is not None and goal.rid not in ('', rid) and self._clock() >= goal.until_ms

    def _expire_goal(self) -> Tuple[SessionOutput, Optional[GoalKind]]:
        goal = self._goal
        if goal is None or not self._is_goal_expired():
            return self.take_held_output(), None

        return self.receive(ServerUpdate()), goal.kind

    def _report_no_answer(self, goal: Goal, output: SessionOutput) -> None:
        if self._is_active is not (goal.kind is GoalKind.TAKE):
            self._emit_error(YnisonTimeoutError('Сервер не ответил на запрос активности'), output)

    def _is_waiting_start(self) -> bool:
        return self._goal is not None and self._goal.command is not None

    def _request_activity(
        self, kind: GoalKind, output: SessionOutput, command: Optional[PlayQueueCommand] = None
    ) -> None:
        now_ms = self._clock()
        timeout_ms = _TAKEOVER_TIMEOUT_MS if command is not None else _ACTIVITY_TIMEOUT_MS
        self._goal = output.goal = Goal(kind, '', now_ms + timeout_ms, command)

        if not self._is_ready:
            return
        if command is not None and not self._adapter.needs_activation:
            self._commit_remote(command, Interception.IF_NO_ONE_ACTIVE, output)
        else:
            device_id = self._device_id if kind is GoalKind.TAKE else None
            output.payloads.append(self._adapter.encode_active_device(device_id, now_ms))
        self._goal.rid = str(output.payloads[-1].get('rid', ''))

    def _retake(self, output: SessionOutput) -> None:
        if self._is_ready:
            self._request_activity(GoalKind.TAKE, output)
        else:
            self._goal = None

    def _change_start(self, command: Command, output: SessionOutput) -> None:
        goal = self._goal
        if goal is not None and goal.command is not None:
            goal.command = replace(goal.command, paused=isinstance(command, PauseCommand))
        if not self._adapter.needs_activation:
            self._commit_remote(command, Interception.NONE, output)

    def _cancel_start(self, output: SessionOutput, is_activated: bool = False) -> None:
        if self._goal is not None and self._goal.action is not None:
            self._goal.action.is_cancelled = True
        can_pause = self._is_ready and (is_activated or not self._adapter.needs_activation)
        if can_pause and self._state.current_item is not None:
            self._commit_remote(PauseCommand(), Interception.NONE, output)

        self._request_activity(GoalKind.RELEASE, output)

    def _suspend_goal(self) -> None:
        if self._goal is None:
            return

        self._goal.rid = ''
        if self._goal.kind is GoalKind.TAKE and self._goal.command is None:
            self._goal = None

    def _settle_goal(self, update: ServerUpdate, is_expired: bool) -> Optional[Goal]:
        goal = self._goal
        if goal is None:
            return None
        if is_expired:
            self._goal = None
            if goal.action is not None:
                goal.action.is_cancelled = True

            return goal
        if not update.has_active_device:
            return None

        is_own = update.active_device_id == self._device_id
        is_foreign = update.active_device_id is not None and not is_own
        is_answer = goal.rid in ('', update.rid)
        is_replaced = is_foreign and self._is_active
        is_started = goal.command is not None and is_own and update.rid == ''
        if not is_answer and not is_replaced and not is_started:
            return None

        self._goal = None

        return goal

    def _resolve_active_device(
        self, update: ServerUpdate, settled: Optional[Goal], output: SessionOutput
    ) -> Optional[str]:
        known_id = self._state.active_device_id
        if not update.has_active_device:
            return known_id

        is_resuming = self._is_resuming
        self._is_resuming = False
        is_own = update.active_device_id == self._device_id
        if known_id == self._device_id and not self._is_active:
            known_id = None

        goal = self._goal
        if goal is not None and (goal.command is not None or is_own is not (goal.kind is GoalKind.TAKE)):
            if goal.kind is GoalKind.TAKE:
                goal.has_seen_device = True
                goal.seen_device_id = update.active_device_id
            is_foreign_shown = goal.kind is GoalKind.RELEASE and not is_own

            return update.active_device_id if is_foreign_shown else known_id
        if settled is not None and settled.kind is GoalKind.RELEASE and settled.rid == '':
            return known_id if is_own else update.active_device_id
        if update.active_device_id is not None or not self._is_active or not is_resuming:
            return update.active_device_id

        self._request_activity(GoalKind.TAKE, output)
        self._has_unsent_edits = self._has_unsent_edits or self._rejection_count == 0

        return self._device_id

    def _get_pending_start(self, settled: Optional[Goal]) -> Optional[PlayQueueCommand]:
        if settled is None or settled.command is None:
            return None

        command = settled.command
        if settled.rid != '':
            return command if self._adapter.needs_activation else None

        status = self._state.status
        is_applied = _get_ids(self._state.queue) == _get_ids(command.queue) and status.paused == command.paused

        return command if not self._is_active or not is_applied else None

    def _pursue_goal(
        self,
        settled: Optional[Goal],
        start: Optional[PlayQueueCommand],
        update: ServerUpdate,
        output: SessionOutput,
    ) -> None:
        if settled is None:
            return

        is_restored = settled.rid == ''
        settled.is_repeated = is_restored
        if start is not None and (self._is_active or (is_restored and self._state.active_device_id is None)):
            generation = self._state.queue.generation
            self._repeat_action(lambda: self.execute(start), output)
            if self._state.queue.generation != generation:
                self._takeover_generation = self._state.queue.generation
        elif start is not None:
            self._emit_error(YnisonConflictError('Устройство не стало активным, команда не выполнена'), output)
        elif is_restored and settled.kind is GoalKind.RELEASE and update.active_device_id == self._device_id:
            if self._is_active:
                self._request_activity(GoalKind.RELEASE, output)
            else:
                self._cancel_start(output, is_activated=True)

    def _merge_devices(self, update: ServerUpdate) -> Tuple[PlaybackDevice, ...]:
        if update.devices is None:
            return self._state.devices
        if not update.is_partial_devices:
            return update.devices

        changed = {device.id: device for device in update.devices}
        known = tuple(changed.pop(device.id, device) for device in self._state.devices)

        return (*known, *changed.values())

    def _get_incoming_queue(self, update: ServerUpdate) -> Optional[Queue]:
        if update.queue is not None or update.options is None:
            return update.queue

        return queue_ops.normalize(
            replace(
                self._state.queue,
                repeat_mode=update.options.repeat_mode,
                shuffle=update.options.shuffle,
                version=update.options.version,
            )
        )

    def _receive_as_remote(
        self, update: ServerUpdate, now_ms: int, output: SessionOutput, is_first: bool = False
    ) -> None:
        state = self._state
        queue = self._get_incoming_queue(update)
        status = update.status
        accepted = (Verdict.ADOPT, Verdict.CONFLICT)
        queue_verdict = Verdict.IGNORE
        status_verdict = Verdict.IGNORE

        if queue is not None:
            queue_verdict = self._sync.judge_queue(state.queue, queue, now_ms, is_player=False)
            if is_first and queue_verdict is Verdict.IGNORE:
                queue_verdict = Verdict.ADOPT
        if status is not None:
            status_verdict = self._sync.judge_status(state.status, status, now_ms, is_player=False)
            is_same_version = status.version.id == state.status.version.id
            if is_first or (update.is_disconnect_pause and is_same_version):
                self._sync.server_status = status
                status_verdict = Verdict.ADOPT

        if queue is not None and queue_verdict in accepted:
            raw = update.player_message if update.player_message is not None else state.raw
            merged = self._sync.merge_queue(state.queue, queue)
            state = replace(state, queue=_mark_generation(state.queue, merged), raw=raw)
            self._set_revision(queue.version.id, state.queue)
        if status is not None and status_verdict in accepted:
            state = replace(state, status=status)
            self._set_revision(status.version.id, state.queue)

        self._state = state

        if queue_verdict is Verdict.CONFLICT:
            self._emit_error(YnisonConflictError('Очередь изменило другое устройство'), output)

    def _publish_unsent(self, update: ServerUpdate, is_resumed: bool, now_ms: int, output: SessionOutput) -> None:
        if self._is_active and self._has_unsent_edits:
            self._publish(ReportKind.STATE, now_ms, output)
        elif self._is_active and is_resumed and self._needs_status(update):
            self._publish(ReportKind.STATUS, now_ms, output)
        self._has_unsent_edits = False

    def _publish_verdicts(self, queue: Verdict, status: Verdict, now_ms: int, output: SessionOutput) -> None:
        published = (Verdict.CONFLICT, Verdict.LOST)
        if self._has_unsent_edits:
            return

        if queue in published:
            self._publish(ReportKind.STATE, now_ms, output)
        elif status in published and self._rejection_count < _REJECTED_STATUS_COUNT:
            self._publish(ReportKind.STATUS, now_ms, output)

    def _count_rejection(self) -> None:
        if not self._is_ready:
            self._is_rejected = True
            self._rejection_count = max(self._rejection_count, 1)

            return

        is_restored = self._restored_at_ms is not None and self._clock() - self._restored_at_ms >= _DELIVERY_TTL_MS
        if self._rejection_count == 1 and is_restored:
            self._rejection_count = 0
        if self._rejection_count > 0:
            self._is_rejected = True
            self._rejection_count = min(self._rejection_count + 1, _REJECTED_STATUS_COUNT)

    def _needs_status(self, update: ServerUpdate) -> bool:
        if self._rejection_count > 0:
            return self._rejection_count == _REJECTED_STATE_COUNT

        status = self._state.status
        is_unnoticed = update.active_device_id == self._device_id
        is_same_state = update.status is not None and update.status.version.id == status.version.id

        return self._adapter.has_shared_version and is_unnoticed and is_same_state and not status.paused

    def _is_refused(self, queue: Queue) -> bool:
        if self._refused_queue is None or not _is_same_items(queue.items, self._refused_queue.items):
            return False

        items = self._state.queue.items
        sent = tuple(items[index] for index in self._get_window_indices(self._state.queue))

        return not _is_same_items(queue.items, sent)

    def _judge_player_queue(self, queue: Queue, now_ms: int) -> Tuple[Verdict, bool]:
        current = self._state.queue
        verdict = self._sync.judge_queue(current, queue, now_ms, is_player=True)
        if self._rejection_count < _REJECTED_STATE_COUNT:
            return verdict, False

        judged = self._judge_after_rejection(verdict, queue)
        is_dropped = verdict in (Verdict.ADOPT, Verdict.CONFLICT) and judged is Verdict.IGNORE

        return judged, is_dropped and _is_new_item(current, queue)

    def _judge_after_rejection(self, verdict: Verdict, queue: Queue) -> Verdict:
        if verdict not in (Verdict.ADOPT, Verdict.CONFLICT) or self._is_refused(queue):
            return Verdict.IGNORE

        self._finish_restoring()

        return verdict

    def _finish_restoring(self) -> None:
        if self._rejection_count > 1 or self._restored_at_ms is None:
            self._restored_at_ms = self._clock()
        self._rejection_count = min(self._rejection_count, 1)

    def _skip_state(self, update: ServerUpdate, now_ms: int) -> None:
        server_status = self._sync.server_status
        queue = self._get_incoming_queue(update)

        if queue is not None:
            _ = self._sync.judge_queue(self._state.queue, queue, now_ms, is_player=True)
            self._refused_queue = queue
        if update.status is not None:
            _ = self._sync.judge_status(self._state.status, update.status, now_ms, is_player=True)

        self._sync.server_status = server_status

    def _receive_as_player(self, update: ServerUpdate, now_ms: int, output: SessionOutput) -> None:
        state = self._state
        incoming_queue = self._get_incoming_queue(update)
        incoming_status = update.status
        queue_verdict = Verdict.IGNORE
        status_verdict = Verdict.IGNORE
        is_new_item = False
        is_other_track = False
        is_resumed = False

        if incoming_queue is not None:
            queue_verdict, is_other_track = self._judge_player_queue(incoming_queue, now_ms)
        if update.is_disconnect_pause:
            status_verdict = Verdict.LOST
        elif incoming_status is not None:
            status_verdict = self._sync.judge_status(state.status, incoming_status, now_ms, is_player=True)
            if is_other_track:
                status_verdict = Verdict.IGNORE

        if incoming_queue is not None and queue_verdict in (Verdict.ADOPT, Verdict.CONFLICT):
            merged = self._sync.merge_queue(state.queue, incoming_queue)
            is_new_item = _is_new_item(state.queue, merged)
            status = restart_status(state, merged, now_ms) if is_new_item else state.status
            queue = _mark_generation(state.queue, merged)
            state = replace(state, queue=queue, status=status, raw=update.player_message)
            self._sync.server_status = state.status

        if incoming_status is not None and status_verdict in (Verdict.ADOPT, Verdict.CONFLICT):
            is_resumed = self._follow_status(state.status, incoming_status, now_ms)
            state = replace(state, status=_adopt_status(state.status, incoming_status, now_ms))

        previous = self._state
        self._state = state

        if is_new_item:
            self._reload(now_ms, output)
        elif not is_resumed or not self._resume_advance(output):
            self._call_status_changes(previous.status, state.status, now_ms, output)

        if queue_verdict is Verdict.CONFLICT:
            self._emit_error(YnisonConflictError('Очередь изменило другое устройство'), output)
        self._publish_verdicts(queue_verdict, status_verdict, now_ms, output)
        _ = self._resume_starved(output)

    def _receive_command(self, command: Command, revision: str, now_ms: int, output: SessionOutput) -> None:
        expanded: Optional[Command] = command
        try:
            if command.uses_index:
                expanded = expand_command(command, self._get_seen_indices(revision))
        except YnisonConflictError as e:
            self._emit_error(e, output)
            self._publish(ReportKind.STATE, now_ms, output)

            return

        if expanded is None:
            logger.debug('Ynison: элементы, которые удаляет команда %r, уже удалены', command)

            return

        try:
            self._run_as_player(expanded, output)
        except YnisonError as e:
            self._emit_error(e, output)

    def _activate(self, now_ms: int, output: SessionOutput, settled: Optional[Goal], is_starting: bool) -> None:
        self._error_count = 0
        self._action_ms = now_ms

        if not is_starting and self._state.current_item is not None:
            self._restart_position(settled, now_ms, output)
            self._reload(now_ms, output)

    def _restart_position(self, settled: Optional[Goal], now_ms: int, output: SessionOutput) -> None:
        status = self._state.status
        is_own = status.version.device_id == self._device_id
        if settled is None or settled.command is None or settled.rid == '' or not is_own:
            return

        position_ms = max(0, min(status.position_ms, settled.command.position_ms))
        delay_ms = abs(status.get_position_ms(now_ms) - position_ms)
        self._state = replace(self._state, status=replace(status, position_ms=position_ms, timestamp_ms=now_ms))
        if delay_ms > _SEEK_TOLERANCE_MS and not self._has_unsent_edits:
            self._publish(ReportKind.STATUS, now_ms, output)

    def _deactivate(self, output: SessionOutput) -> None:
        self._is_active = False
        self._rejection_count = 0
        self._extending = None
        self._forget_advance()
        self._sync.reset()
        self._call_stop(output)

        if self._settings.mute_events_if_passive and self._is_ready:
            output.payloads.append(self._encode_mute(self._clock()))

    def _check_expected(self, command: Command, expected: Optional[Queue]) -> None:
        if expected is None:
            return

        current = self._state.queue
        is_replaced = expected.generation != current.generation
        is_shifted = command.uses_index and not _is_same_items(expected.items, current.items)

        if is_replaced or is_shifted:
            raise YnisonConflictError('Очередь изменилась, команда относится к прежней')

    def _can_take_over(self) -> bool:
        return self._can_play() and (self._state.active_device_id is None or self._goal is not None)

    def _can_play(self) -> bool:
        return self._profile.can_be_player and self._profile.connection_type is not ConnectionType.SPECTATOR

    def _set_revision(self, revision: str, queue: Queue) -> None:
        self._follow_items(queue)
        self._revision = revision
        self._window_history.add(revision, self._get_window_indices(queue))

    def _follow_items(self, queue: Queue) -> None:
        history = self._window_history
        history.follow(queue.items, is_same=_is_same_items(history.items, queue.items))

    def _get_window_indices(self, queue: Queue) -> Sequence[int]:
        indices = self._sync.window_indices

        return indices if indices is not None else range(len(queue.items))

    def _get_seen_indices(self, revision: str) -> Sequence[Optional[int]]:
        if revision == '':
            return self._get_window_indices(self._state.queue)

        self._follow_items(self._state.queue)
        indices = self._window_history.find(revision)
        if indices is None:
            raise YnisonConflictError('Команда относится к прежней очереди')

        return indices

    def _remember_action(
        self, output: SessionOutput, action: Callable[[], SessionOutput], is_takeover: bool = False
    ) -> None:
        rids = {str(payload.get('rid', '')) for payload in output.payloads}
        if len(rids) > 0:
            delivered_at_ms = None if self._adapter.confirms_actions else self._clock() + _DELIVERY_TTL_MS
            output.action = SentAction(rids, action, is_takeover, delivered_at_ms)
            self._sent_actions.add(output.action)
            if output.goal is not None:
                output.goal.action = output.action

    def _repeat_command(self, command: Command, queue: Queue) -> SessionOutput:
        is_shifted = _get_ids(queue) != _get_ids(self._state.queue)
        if command.uses_index and is_shifted:
            raise YnisonConflictError('Очередь изменилась, команда относится к прежней')

        return self.execute(command)

    def _repeat_postponed(self, output: SessionOutput) -> None:
        actions = self._rejected_actions
        self._rejected_actions = []

        for action in actions:
            if not action.is_cancelled:
                action.is_repeated = True
                self._repeat_action(action.repeat, output)

    def _repeat_action(self, action: Callable[[], SessionOutput], output: SessionOutput) -> None:
        try:
            output.append(action())
        except YnisonError as e:
            self._emit_error(e, output)

    def _take_over(self, command: Command, output: SessionOutput) -> None:
        if not isinstance(command, PlayQueueCommand):
            if isinstance(command, StartCommand):
                self._request_build(command, output)

            return

        goal = self._goal
        if goal is not None and goal.kind is GoalKind.TAKE and self._adapter.needs_activation:
            goal.command = command
            goal.until_ms = self._clock() + _TAKEOVER_TIMEOUT_MS
        else:
            self._request_activity(GoalKind.TAKE, output, command)

    def _run_as_player(self, command: Command, output: SessionOutput) -> None:
        if isinstance(command, StartCommand):
            self._request_build(command, output)
        elif self._state.queue.type is QueueType.UNKNOWN and not isinstance(command, PlayQueueCommand):
            raise YnisonUnsupportedError('Текущая очередь не поддерживается библиотекой, сначала запустите другую')
        elif isinstance(command, NextTrackCommand):
            self._advance(command, output, is_strict=True)
        else:
            now_ms = self._clock()
            if isinstance(command, PauseCommand):
                self._pause_advance()
            elif isinstance(command, SeekCommand):
                self._forget_advance()
            elif isinstance(command, PlayCommand) and self._resume_advance(output):
                return
            transition = command.apply(self._state, self._make_context(now_ms))
            if isinstance(command, PlayQueueCommand):
                self._window_history.clear()
            self._commit(transition, now_ms, output)
            _ = self._resume_starved(output)

    def _run_as_remote(self, command: Command, output: SessionOutput) -> None:
        is_forwarded = self._adapter.forwards_commands
        needs_active_device = is_forwarded or command.is_status_change

        if isinstance(command, StartCommand) and not is_forwarded:
            self._request_build(command, output)

            return
        if command.capability not in self._adapter.capabilities:
            raise YnisonUnsupportedError(f'Протокол не поддерживает действие {command.capability.value}')
        if needs_active_device and self._state.active_device_id is None:
            raise YnisonNoActiveDeviceError('Нет активного устройства, которое выполнит команду')

        if is_forwarded:
            queue = self._state.queue
            narrowed = narrow_command(command, self._get_window_indices(queue), len(queue.items))
            output.payloads.append(self._adapter.encode_command(narrowed, self._revision))
        else:
            if not isinstance(command, PlayIndexCommand):
                queue = self._state.queue
                _ = narrow_command(command, self._get_window_indices(queue), len(queue.items))
            self._commit_remote(command, Interception.NONE, output)

    def _commit_remote(self, command: Command, interception: Interception, output: SessionOutput) -> None:
        previous = self._state
        now_ms = self._clock()
        transition = command.apply(previous, self._make_context(now_ms))
        self._state = transition.state
        self._action_ms = now_ms

        self._publish(transition.report, now_ms, output, interception)
        self._emit_changes(previous, now_ms, output)

    def _request_build(self, command: StartCommand, output: SessionOutput) -> None:
        if not self._has_queue_provider:
            raise YnisonUnsupportedError('Для запуска источника нужен queue_provider')

        output.build = command

    def _advance(self, command: NextTrackCommand, output: SessionOutput, is_strict: bool = False) -> None:
        now_ms = self._clock()
        try:
            transition = command.apply(self._state, self._make_context(now_ms))
        except YnisonQueueBoundaryError:
            if self._can_extend():
                self._waiting_advance = command
                self._request_extension(output)
            elif is_strict:
                raise
            else:
                self._finish_queue(output, is_starved=self._state.queue.wave is not None)

            return

        self._commit(transition, now_ms, output)

    def _commit(self, transition: Transition, now_ms: int, output: SessionOutput) -> None:
        previous = self._state
        self._state = transition.state
        self._action_ms = now_ms

        if transition.is_reload:
            self._reload(now_ms, output)
        else:
            self._call_status_changes(previous.status, self._state.status, now_ms, output, seek_tolerance_ms=0)

        self._publish(ReportKind.STATE if transition.is_reload else transition.report, now_ms, output)
        self._emit_changes(previous, now_ms, output, is_reload=transition.is_reload)

    def _finish_queue(self, output: SessionOutput, is_starved: bool) -> None:
        previous = self._state
        now_ms = self._clock()
        status = replace(previous.status, position_ms=previous.status.duration_ms, paused=True, timestamp_ms=now_ms)
        self._state = replace(previous, status=status)
        self._action_ms = now_ms
        self._forget_advance()
        self._starved_at_ms = now_ms if is_starved else None

        self._publish(ReportKind.STATUS, now_ms, output)
        self._emit_changes(previous, now_ms, output)

    def _make_undo(self) -> Callable[[], None]:
        state = self._state
        waiting = self._waiting_advance
        paused = self._paused_advance
        starved_at_ms = self._starved_at_ms

        def undo() -> None:
            self._state = state
            self._waiting_advance = waiting
            self._paused_advance = paused
            self._starved_at_ms = starved_at_ms

        return undo

    def _forget_advance(self) -> None:
        self._waiting_advance = None
        self._paused_advance = None
        self._starved_at_ms = None

    def _pause_advance(self) -> None:
        if self._waiting_advance is None and self._starved_at_ms is None:
            return

        command = self._waiting_advance
        self._forget_advance()
        self._paused_advance = command if command is not None else NextTrackCommand(is_natural=True)

    def _resume_advance(self, output: SessionOutput) -> bool:
        command = self._paused_advance
        if command is None and self._starved_at_ms is not None:
            command = NextTrackCommand(is_natural=True)
        if command is None or (not self._has_next() and not self._can_extend()):
            return False

        previous = self._state
        now_ms = self._clock()
        self._forget_advance()
        self._state = replace(previous, status=replace(freeze_status(previous.status, now_ms), paused=False))
        self._action_ms = now_ms
        self._advance(command, output)

        if self._waiting_advance is not None:
            self._publish(ReportKind.STATUS, now_ms, output)
            self._emit_changes(previous, now_ms, output)

        return True

    def _follow_status(self, status: PlaybackStatus, incoming: PlaybackStatus, now_ms: int) -> bool:
        is_moved = abs(incoming.get_position_ms(now_ms) - status.get_position_ms(now_ms)) > _SEEK_TOLERANCE_MS
        if is_moved:
            self._forget_advance()
        elif incoming.paused and not status.paused:
            self._pause_advance()

        return status.paused and not incoming.paused

    def _has_next(self) -> bool:
        queue = self._state.queue

        return queue_ops.has_recommendation(queue) or queue_ops.find_neighbour(queue, 1) is not None

    def _resume_starved(self, output: SessionOutput) -> bool:
        if self._starved_at_ms is None or not self._is_active or not self._has_next():
            return False

        self._starved_at_ms = None
        self._advance(NextTrackCommand(is_natural=True), output)

        return True

    def _can_extend(self) -> bool:
        return self._has_queue_provider and self._state.queue.wave is not None

    def _request_extension(self, output: SessionOutput) -> None:
        if self._extending is not None and self._extending.generation == self._state.queue.generation:
            return

        self._extending = self._state.queue
        self._extension_failures = 0
        output.extend = self._state.queue

    def _reload(self, now_ms: int, output: SessionOutput) -> None:
        self._forget_advance()
        item = self._state.current_item
        if item is None:
            self._call_stop(output)

            return

        status = self._state.status
        position_ms = status.get_position_ms(now_ms)
        paused = status.paused
        self._loading = self._call(output, CallKind.LOAD, lambda handler: handler.load(item, position_ms, paused), item)
        self._call_speed(status.speed, output)

        queue = self._state.queue
        is_last = queue_ops.find_neighbour(queue, 1) is None
        if self._can_extend() and is_last and not queue_ops.has_recommendation(queue):
            self._request_extension(output)

    def _make_context(self, now_ms: int) -> CommandContext:
        return CommandContext(
            now_ms=now_ms,
            previous_threshold_ms=self._settings.previous_threshold_ms,
            rng=self._rng,
            new_id=messages.generate_request_id,
        )

    def _is_progress_expected(self, status: PlaybackStatus, item: QueueItem, now_ms: int) -> bool:
        is_infinite = item.type is ItemType.INFINITE
        if status.duration_ms == 0 and not is_infinite:
            return True

        known = self._sync.server_status
        if known is None or known.paused != status.paused or known.duration_ms != status.duration_ms:
            return False

        return abs(known.get_position_ms(now_ms) - status.position_ms) <= _PROGRESS_TOLERANCE_MS

    def _publish(
        self,
        report: ReportKind,
        now_ms: int,
        output: SessionOutput,
        interception: Interception = Interception.NONE,
    ) -> None:
        self._follow_items(self._state.queue)
        if not self._is_ready:
            self._has_unsent_edits = True

            return

        if report is ReportKind.STATUS:
            self._stamp_status(now_ms)
            output.payloads.append(self._adapter.encode_status(self._state, now_ms))

            return

        seen = self._get_window_indices(self._state.queue)
        state = self._stamp_state(now_ms)
        is_same_window = tuple(seen) == tuple(self._get_window_indices(self._state.queue))
        if report is ReportKind.OPTIONS and is_same_window:
            output.payloads.append(self._adapter.encode_options(state, now_ms))
        else:
            self._finish_restoring()
            output.payloads.append(self._adapter.encode_state(state, now_ms, interception))

    def _stamp_status(self, now_ms: int) -> None:
        version = self._adapter.new_version(self._device_id, now_ms)
        status = replace(freeze_status(self._state.status, now_ms), version=version)

        self._state = replace(self._state, status=status)
        self._set_revision(version.id, self._state.queue)
        self._sync.register_status(limit_status(status), now_ms)

    def _stamp_state(self, now_ms: int) -> PlaybackState:
        queue = replace(self._state.queue, version=self._adapter.new_version(self._device_id, now_ms))
        window = self._sync.make_window(queue, self._is_active)
        version = window.queue.version
        status = replace(freeze_status(self._state.status, now_ms), version=version)

        self._state = replace(self._state, status=status, queue=replace(queue, version=version))
        self._sync.register_state(limit_status(status), window, now_ms)
        self._set_revision(version.id, self._state.queue)

        return replace(self._state, queue=window.queue)

    def _stamp_volume(self, now_ms: int) -> None:
        self._volume_version = self._adapter.new_version(self._device_id, now_ms)
        self._volume_versions.register(self._volume_version, now_ms)
        self._sent_volumes.append((now_ms, self._volume))

    def _publish_volume(self, volume: float, now_ms: int, output: SessionOutput) -> None:
        self._volume = volume
        if not self._is_ready:
            return

        self._stamp_volume(now_ms)
        output.payloads.append(self._adapter.encode_volume(self._device_id, volume, self._volume_version, now_ms))
        self._mirror_volume(self._device_id, volume, now_ms, output)

    def _mirror_volume(self, device_id: str, volume: float, now_ms: int, output: SessionOutput) -> None:
        if self._adapter.confirms_volume:
            return

        previous = self._state
        devices = tuple(
            replace(device, volume=volume) if device.id == device_id else device for device in previous.devices
        )
        self._state = replace(previous, devices=devices)
        self._emit_changes(previous, now_ms, output)

    def _receive_volume(self, update: ServerUpdate, now_ms: int, output: SessionOutput) -> None:
        devices = update.devices if update.devices is not None else ()
        device = next((item for item in devices if item.id == self._device_id), None)

        if device is None or self._is_known_volume(device, now_ms):
            return

        is_changed = abs(device.volume - self._volume) > _VOLUME_PRECISION
        self._volume = device.volume
        self._volume_version = device.volume_version

        if is_changed:
            self._call_volume(output)

    def _is_known_volume(self, device: PlaybackDevice, now_ms: int) -> bool:
        origin = self._volume_versions.classify(device.volume_version)
        if origin is not VersionOrigin.UNVERSIONED:
            return origin in (VersionOrigin.STALE, VersionOrigin.KNOWN)

        return any(
            abs(device.volume - volume) <= _VOLUME_PRECISION
            for sent_ms, volume in self._sent_volumes
            if now_ms - sent_ms <= _VOLUME_ECHO_TTL_MS
        )

    def _encode_mute(self, now_ms: int) -> Payload:
        return self._adapter.encode_session_params(mute_events_if_passive=True, action_ms=now_ms)

    def _call_status_changes(
        self,
        previous: PlaybackStatus,
        status: PlaybackStatus,
        now_ms: int,
        output: SessionOutput,
        seek_tolerance_ms: Optional[int] = None,
    ) -> None:
        if seek_tolerance_ms is None:
            is_same_mode = previous.paused == status.paused and previous.speed == status.speed
            seek_tolerance_ms = _SEEK_TOLERANCE_MS if is_same_mode else _PROGRESS_TOLERANCE_MS

        position_ms = status.get_position_ms(now_ms)
        drift_ms = abs(position_ms - previous.get_position_ms(now_ms))

        self._call_speed(status.speed, output)
        if drift_ms > seek_tolerance_ms:
            _ = self._call(output, CallKind.SEEK, lambda handler: handler.seek(position_ms))
        if status.paused and not previous.paused:
            _ = self._call(output, CallKind.PAUSE, lambda handler: handler.pause())
        elif previous.paused and not status.paused:
            _ = self._call(output, CallKind.PLAY, lambda handler: handler.play())

    def _call_speed(self, speed: float, output: SessionOutput) -> None:
        if speed == self._handler_speed:
            return

        self._handler_speed = speed
        _ = self._call(output, CallKind.SPEED, lambda handler: handler.set_speed(speed))

    def _call_stop(self, output: SessionOutput) -> None:
        self._loading = None
        _ = self._call(output, CallKind.STOP, lambda handler: handler.stop())

    def _call_volume(self, output: SessionOutput) -> None:
        volume = self._volume
        _ = self._call(output, CallKind.VOLUME, lambda handler: handler.set_volume(volume))

    def _call(
        self,
        output: SessionOutput,
        kind: CallKind,
        invoke: Callable[[PlayerHandler], object],
        item: Optional[QueueItem] = None,
    ) -> Optional[Call]:
        handler = self._handler
        if handler is None:
            return None

        call = Call(kind, lambda: invoke(handler), item)
        output.calls.append(call)

        return call

    def _emit_changes(
        self, previous: PlaybackState, now_ms: int, output: SessionOutput, is_reload: bool = False
    ) -> None:
        state = self._state

        if state.devices != previous.devices:
            output.calls.extend(self._events.devices.make_calls(state.devices))
        if state.active_device_id != previous.active_device_id:
            output.calls.extend(self._events.active_device.make_calls(state.active_device))

        is_queue_changed = state.queue != previous.queue
        if is_queue_changed:
            output.calls.extend(self._events.queue.make_calls(state.queue))
        if is_queue_changed or is_reload or not _is_continuation(previous.status, state.status, now_ms):
            output.calls.extend(self._events.playback.make_calls(state))

    def _get_connection(self) -> ConnectionState:
        if not self._is_running:
            return ConnectionState.DISCONNECTED
        if not self._is_ready:
            return ConnectionState.CONNECTING

        return ConnectionState.ACTIVE if self._is_active else ConnectionState.PASSIVE

    def _emit_connection(self, output: SessionOutput) -> None:
        state = self._get_connection()
        if state is self._reported_connection:
            return

        output.calls.extend(self._events.connection.make_calls(state))
        self._reported_connection = state

    def _emit_error(self, error: YnisonError, output: SessionOutput) -> None:
        output.calls.extend(self._events.error.make_calls(error))


def _report_unknown_result() -> SessionOutput:
    raise YnisonError('Сервер перешёл на первую версию протокола и не сообщил, выполнена ли команда')


def supports_connection(adapter: ProtocolAdapter, profile: DeviceProfile) -> bool:
    """Проверяет, что протокол умеет подключать устройство заданным способом.

    Args:
        adapter: Адаптер протокола.
        profile: Описание устройства.

    Returns:
        :obj:`bool`: Поддерживается ли тип подключения.
    """
    required = _CONNECTION_CAPABILITIES.get(profile.connection_type)

    return required is None or required in adapter.capabilities


def _get_ids(queue: Queue) -> List[str]:
    return [item.id for item in queue.items]


def _limit_volume(volume: float) -> float:
    return max(0.0, min(1.0, volume))


def _mark_generation(current: Queue, incoming: Queue) -> Queue:
    is_changed = not _is_same_items(current.items, incoming.items)

    return replace(incoming, generation=current.generation + 1 if is_changed else current.generation)


def _is_same_items(current: Tuple[QueueItem, ...], incoming: Tuple[QueueItem, ...]) -> bool:
    if current is incoming:
        return True

    return len(current) == len(incoming) and all(
        _get_item_key(item) == _get_item_key(other) for item, other in zip(current, incoming)
    )


def _get_item_key(item: QueueItem) -> Tuple[object, ...]:
    return item.id, item.album_id, item.type, item.batch_id, item.source, item.analytics


def _measure(
    status: PlaybackStatus, item: QueueItem, position_ms: int, duration_ms: int, now_ms: int
) -> PlaybackStatus:
    if item.type is ItemType.INFINITE:
        return replace(status, position_ms=0, duration_ms=0, timestamp_ms=now_ms)

    duration_ms = duration_ms if duration_ms > 0 else status.duration_ms
    position_ms = max(0, position_ms)

    if duration_ms > 0:
        position_ms = min(position_ms, duration_ms)

    return replace(status, position_ms=position_ms, duration_ms=duration_ms, timestamp_ms=now_ms)


def _adopt_status(current: PlaybackStatus, incoming: PlaybackStatus, now_ms: int) -> PlaybackStatus:
    duration_ms = incoming.duration_ms if incoming.duration_ms > 0 else current.duration_ms
    is_unknown = incoming.duration_ms == 0 and incoming.position_ms == 0
    position_ms = current.get_position_ms(now_ms) if is_unknown else incoming.get_position_ms(now_ms)

    return replace(incoming, position_ms=position_ms, duration_ms=duration_ms, timestamp_ms=now_ms)


def _is_new_item(current: Queue, incoming: Queue) -> bool:
    current_item = current.current_item
    incoming_item = incoming.current_item

    if current_item is None or incoming_item is None:
        return current_item is not incoming_item
    if current_item.id != incoming_item.id:
        return True

    is_same_list = _get_ids(current) == _get_ids(incoming)

    return is_same_list and current.current_index != incoming.current_index


def _is_continuation(previous: PlaybackStatus, status: PlaybackStatus, now_ms: int) -> bool:
    if (previous.paused, previous.speed, previous.duration_ms) != (status.paused, status.speed, status.duration_ms):
        return False

    return abs(previous.get_position_ms(now_ms) - status.get_position_ms(now_ms)) <= _SEEK_TOLERANCE_MS
