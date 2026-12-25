"""Интерфейс адаптера протокола."""

import abc
from typing import ClassVar, Dict, FrozenSet, Optional

from yandex_music.ynison._core.commands import Command
from yandex_music.ynison._protocol.device_snapshot import DeviceSnapshot
from yandex_music.ynison._protocol.interception import Interception
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison.playback import Capability, PlaybackState, StateVersion

Payload = Dict[str, object]
"""Сообщение серверу, готовое к сериализации в JSON."""


class ProtocolAdapter(abc.ABC):
    """Переводит публичную модель в сообщения протокола и обратно.

    Адаптер не хранит состояние сессии и не выполняет ввод-вывод. Версии назначает
    :class:`yandex_music.ynison._core.session.PlayerSession` через :meth:`new_version`
    и передаёт внутри состояния: `state.status.version` и `state.queue.version`.

    Attributes:
        service (:obj:`str`): Путь сервиса состояния.
        capabilities (:obj:`frozenset` из :obj:`yandex_music.ynison.playback.Capability`): Поддерживаемые действия.
        forwards_commands (:obj:`bool`): Пересылает ли сервер команды пульта активному устройству.
            Иначе команды превращаются в правки состояния, а :meth:`encode_command` не вызывается.
        has_shared_version (:obj:`bool`): Одна ли версия у очереди и статуса.
        needs_activation (:obj:`bool`): Нужно ли стать активным отдельной командой до первого отчёта.
            Отчёт пассивного устройства сервер не применяет.
        confirms_volume (:obj:`bool`): Возвращает ли сервер громкость тому, кто её изменил.
        confirms_actions (:obj:`bool`): Отвечает ли сервер на каждый запрос.
    """

    service: ClassVar[str]
    capabilities: ClassVar[FrozenSet[Capability]]
    forwards_commands: ClassVar[bool]
    has_shared_version: ClassVar[bool]
    needs_activation: ClassVar[bool] = False
    confirms_volume: ClassVar[bool] = True
    confirms_actions: ClassVar[bool] = True

    @abc.abstractmethod
    def new_version(self, device_id: str, now_ms: int) -> StateVersion:
        """Создаёт уникальную версию для собственной правки.

        Args:
            device_id: Идентификатор своего устройства.
            now_ms: Текущее unix-время в миллисекундах.

        Returns:
            :obj:`yandex_music.ynison.playback.StateVersion`: Новая версия.
        """

    @abc.abstractmethod
    def decode(self, data: Dict[str, object], now_ms: int) -> ServerUpdate:
        """Разбирает фрейм сервера.

        Args:
            data: Содержимое фрейма без ошибки сервера.
            now_ms: Время получения, unix-время в миллисекундах.

        Returns:
            :obj:`yandex_music.ynison._protocol.server_update.ServerUpdate`: Разобранный фрейм.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если фрейм не удалось разобрать.
        """

    @abc.abstractmethod
    def encode_connect(self, device: DeviceSnapshot, state: Optional[PlaybackState], action_ms: int) -> Payload:
        """Собирает первое сообщение после подключения.

        Args:
            device: Своё устройство.
            state: Состояние, которое играет устройство. :obj:`None`, если своего состояния нет.
            action_ms: Unix-время последнего действия в миллисекундах. `0`, если действий не было.

        Returns:
            Сообщение серверу.
        """

    @abc.abstractmethod
    def encode_status(self, state: PlaybackState, action_ms: int) -> Payload:
        """Собирает отчёт об изменении статуса воспроизведения.

        Args:
            state: Состояние после изменения.
            action_ms: Unix-время действия в миллисекундах.

        Returns:
            Сообщение серверу.
        """

    @abc.abstractmethod
    def encode_options(self, state: PlaybackState, action_ms: int) -> Payload:
        """Собирает отчёт об изменении повтора или перемешивания.

        Args:
            state: Состояние после изменения.
            action_ms: Unix-время действия в миллисекундах.

        Returns:
            Сообщение серверу.
        """

    @abc.abstractmethod
    def encode_state(self, state: PlaybackState, action_ms: int, interception: Interception) -> Payload:
        """Собирает отчёт об изменении очереди или текущего элемента.

        Args:
            state: Состояние после изменения.
            action_ms: Unix-время действия в миллисекундах.
            interception: Просьба стать активным устройством.

        Returns:
            Сообщение серверу.
        """

    @abc.abstractmethod
    def encode_command(self, command: Command, revision: str) -> Payload:
        """Собирает команду для активного устройства.

        Args:
            command: Команда.
            revision: Версия состояния, к которой относится команда.

        Returns:
            Сообщение серверу.

        Raises:
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если протокол не умеет эту команду.
        """

    @abc.abstractmethod
    def encode_volume(self, device_id: str, volume: float, version: StateVersion, action_ms: int) -> Payload:
        """Собирает команду изменения громкости.

        Args:
            device_id: Устройство, громкость которого меняется.
            volume: Громкость от `0.0` до `1.0`.
            version: Версия изменения.
            action_ms: Unix-время действия в миллисекундах.

        Returns:
            Сообщение серверу.
        """

    @abc.abstractmethod
    def encode_active_device(self, device_id: Optional[str], action_ms: int) -> Payload:
        """Собирает команду смены активного устройства.

        Args:
            device_id: Новое активное устройство. :obj:`None` сбрасывает активность.
            action_ms: Unix-время действия в миллисекундах.

        Returns:
            Сообщение серверу.
        """

    @abc.abstractmethod
    def encode_session_params(self, mute_events_if_passive: bool, action_ms: int) -> Payload:
        """Собирает команду изменения параметров сессии.

        Args:
            mute_events_if_passive: Не присылать события, пока устройство не активно.
            action_ms: Unix-время действия в миллисекундах.

        Returns:
            Сообщение серверу.
        """
