from dataclasses import dataclass, replace
from typing import ClassVar, Optional, Tuple

from typing_extensions import override

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import restart_status
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState, QueueItem, Source


@dataclass(frozen=True)
class AddTracksCommand(Command):
    """Добавляет элементы в очередь.

    Attributes:
        items (:obj:`tuple` из :obj:`yandex_music.ynison.playback.QueueItem`): Новые элементы.
        at (:obj:`int`, optional): Индекс в исходном порядке, перед которым вставить. По умолчанию конец очереди.
        source (:obj:`yandex_music.ynison.playback.Source`, optional): Источник элементов.
    """

    items: Tuple[QueueItem, ...]
    at: Optional[int] = None
    source: Optional[Source] = None

    capability: ClassVar[Capability] = Capability.EDIT_QUEUE

    @property
    @override
    def uses_index(self) -> bool:
        """Ссылается ли команда на элементы очереди по индексу."""
        return self.at is not None

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        batch_id = context.new_id()
        items = [self._prepare(item, batch_id) for item in self.items]
        queue = queue_ops.insert(state.queue, items, self.at)
        was_empty = state.current_item is None and len(items) > 0
        status = restart_status(state, queue, context.now_ms) if was_empty else state.status

        return Transition(replace(state, queue=queue, status=status), ReportKind.STATE, is_reload=was_empty)

    def _prepare(self, item: QueueItem, batch_id: str) -> QueueItem:
        item = item.with_source(self.source)

        return item if item.batch_id is not None else replace(item, batch_id=batch_id)
