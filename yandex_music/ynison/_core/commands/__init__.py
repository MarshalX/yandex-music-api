"""Команды управления воспроизведением: чистые переходы между состояниями."""

from yandex_music.ynison._core.commands.add_tracks import AddTracksCommand
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.move_item import MoveItemCommand
from yandex_music.ynison._core.commands.next_track import NextTrackCommand
from yandex_music.ynison._core.commands.pause import PauseCommand
from yandex_music.ynison._core.commands.play import PlayCommand
from yandex_music.ynison._core.commands.play_index import PlayIndexCommand
from yandex_music.ynison._core.commands.play_queue import PlayQueueCommand
from yandex_music.ynison._core.commands.previous_track import PreviousTrackCommand
from yandex_music.ynison._core.commands.remove_items import RemoveItemsCommand
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.seek import SeekCommand
from yandex_music.ynison._core.commands.set_repeat import SetRepeatCommand
from yandex_music.ynison._core.commands.set_shuffle import SetShuffleCommand
from yandex_music.ynison._core.commands.set_speed import SetSpeedCommand
from yandex_music.ynison._core.commands.start import StartCommand
from yandex_music.ynison._core.commands.transition import Transition

__all__ = [
    'AddTracksCommand',
    'Command',
    'CommandContext',
    'MoveItemCommand',
    'NextTrackCommand',
    'PauseCommand',
    'PlayCommand',
    'PlayIndexCommand',
    'PlayQueueCommand',
    'PreviousTrackCommand',
    'RemoveItemsCommand',
    'ReportKind',
    'SeekCommand',
    'SetRepeatCommand',
    'SetShuffleCommand',
    'SetSpeedCommand',
    'StartCommand',
    'Transition',
]
