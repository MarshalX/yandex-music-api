"""Выбор версии протокола."""

from typing import Dict, Type

from typing_extensions import Literal

from yandex_music.ynison._protocol.base import ProtocolAdapter
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison._protocol.v2 import V2Adapter

ProtocolName = Literal['v1', 'v2', 'auto']
"""Версия протокола. `auto` начинает со второй и переходит на первую по требованию сервера."""

_INITIAL_ADAPTERS: Dict[str, Type[ProtocolAdapter]] = {'v1': V1Adapter, 'v2': V2Adapter, 'auto': V2Adapter}


class ProtocolSelector:
    """Хранит выбранную версию протокола и заменяет её, когда этого требует сервер."""

    def __init__(self, protocol: ProtocolName) -> None:
        """Создаёт выбор с начальной версией.

        Args:
            protocol: Версия протокола.

        Raises:
            :class:`ValueError`: Если версия неизвестна.
        """
        if protocol not in _INITIAL_ADAPTERS:
            raise ValueError(f'Неизвестная версия протокола {protocol!r}, допустимы: {", ".join(_INITIAL_ADAPTERS)}')

        self._protocol = protocol
        self.adapter = self._make_initial_adapter()

    @property
    def is_v2(self) -> bool:
        """Действует ли вторая версия протокола."""
        return isinstance(self.adapter, V2Adapter)

    @property
    def can_fall_back(self) -> bool:
        """Можно ли перейти на первую версию протокола."""
        return self._protocol == 'auto' and self.is_v2

    def fall_back(self) -> ProtocolAdapter:
        """Переходит на первую версию до вызова :meth:`reset`.

        Returns:
            :obj:`yandex_music.ynison._protocol.base.ProtocolAdapter`: Новый адаптер.
        """
        self.adapter = V1Adapter()

        return self.adapter

    def reset(self) -> ProtocolAdapter:
        """Возвращает начальную версию протокола.

        Returns:
            :obj:`yandex_music.ynison._protocol.base.ProtocolAdapter`: Действующий адаптер.
        """
        if self._protocol == 'auto' and not self.is_v2:
            self.adapter = self._make_initial_adapter()

        return self.adapter

    def _make_initial_adapter(self) -> ProtocolAdapter:
        return _INITIAL_ADAPTERS[self._protocol]()
