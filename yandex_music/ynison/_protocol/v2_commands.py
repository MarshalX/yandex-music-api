"""Команды пульта второй версии протокола."""

import logging
from dataclasses import replace
from typing import Optional, Tuple

from yandex_music.exceptions import YnisonUnsupportedError
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    MoveItemCommand,
    NextTrackCommand,
    PauseCommand,
    PlayCommand,
    PlayIndexCommand,
    PreviousTrackCommand,
    RemoveItemsCommand,
    SeekCommand,
    SetRepeatCommand,
    SetShuffleCommand,
    SetSpeedCommand,
    StartCommand,
)
from yandex_music.ynison._core.commands.set_speed import is_valid_speed
from yandex_music.ynison._protocol.v2_queue import decode_repeat_mode, encode_repeat_mode
from yandex_music.ynison._protocol.v2_sources import decode_item_source, decode_source, encode_source
from yandex_music.ynison._protocol.v2_start import (
    decode_start,
    decode_track_id,
    encode_shuffle_mode,
    encode_start,
    encode_track_id,
)
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import Analytics, QueueItem, Source

logger = logging.getLogger('yandex_music.ynison')


def encode_command(command: Command, revision: str) -> v2.PlayerCommand:
    """Собирает команду для активного устройства.

    Args:
        command: Команда.
        revision: Версия состояния, для которой пользователь отправил команду.

    Returns:
        :obj:`yandex_music.ynison.models.v2.PlayerCommand`: Команда второй версии протокола.

    Raises:
        :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если такой команды в протоколе нет.
    """
    for encode in (_encode_playback, _encode_settings, _encode_queue_edit):
        message = encode(command)
        if message is not None:
            return message.evolve(expected_revision=revision)

    raise YnisonUnsupportedError(f'Ynison v2 не пересылает команду {type(command).__name__}')


def decode_command(message: v2.PlayerCommand) -> Command:
    """Разбирает команду, пересланную активному устройству.

    Args:
        message: Команда второй версии протокола.

    Returns:
        :obj:`yandex_music.ynison._core.commands.Command`: Команда.

    Raises:
        :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если команда или её режим неизвестны библиотеке.
    """
    for decode in (_decode_playback, _decode_settings, _decode_queue_edit):
        command = decode(message.command)
        if command is not None:
            return command

    names = sorted(set(message.to_dict()) - {'expected_revision'})
    raise _reject(f'Неизвестная команда Ynison v2: {", ".join(names)}')


def _encode_playback(command: Command) -> Optional[v2.PlayerCommand]:
    if isinstance(command, PlayCommand):
        return v2.PlayerCommand(play=v2.PlayCommand())
    if isinstance(command, PauseCommand):
        return v2.PlayerCommand(pause=v2.PauseCommand())
    if isinstance(command, NextTrackCommand):
        return v2.PlayerCommand(next=v2.NextCommand())
    if isinstance(command, PreviousTrackCommand):
        return v2.PlayerCommand(prev=v2.PrevCommand(force=command.force))
    if isinstance(command, SeekCommand):
        return v2.PlayerCommand(seek=v2.SeekCommand(position_ms=max(0, command.position_ms)))

    return None


def _encode_settings(command: Command) -> Optional[v2.PlayerCommand]:
    if isinstance(command, SetRepeatCommand):
        repeat_mode = encode_repeat_mode(command.repeat_mode)

        return v2.PlayerCommand(set_repeat_mode=v2.SetRepeatModeCommand(repeat_mode=repeat_mode))
    if isinstance(command, SetShuffleCommand):
        shuffle_mode = encode_shuffle_mode(command.enabled)

        return v2.PlayerCommand(set_shuffle_mode=v2.SetShuffleModeCommand(shuffle_mode=shuffle_mode))
    if isinstance(command, SetSpeedCommand):
        return v2.PlayerCommand(set_playback_speed=v2.SetPlaybackSpeedCommand(speed=command.speed))
    if isinstance(command, StartCommand):
        return v2.PlayerCommand(perform_playback_request=encode_start(command))

    return None


def _encode_queue_edit(command: Command) -> Optional[v2.PlayerCommand]:
    if isinstance(command, PlayIndexCommand):
        return v2.PlayerCommand(play_item=v2.PlayItemCommand(index=command.index))
    if isinstance(command, AddTracksCommand):
        return v2.PlayerCommand(add_tracks_to_queue=_encode_add_tracks(command))
    if isinstance(command, MoveItemCommand):
        move = v2.MovePlayableInQueueCommand(source_index=command.from_index, destination_index=command.to_index)

        return v2.PlayerCommand(move_in_queue=move)
    if isinstance(command, RemoveItemsCommand):
        indices = sorted(set(command.indices))

        return v2.PlayerCommand(remove_from_queue=v2.RemovePlayableFromQueueCommand(indices=indices))

    return None


def _reject(text: str) -> YnisonUnsupportedError:
    logger.warning(text)

    return YnisonUnsupportedError(text)


def _decode_playback(command: object) -> Optional[Command]:
    if isinstance(command, v2.PlayCommand):
        return PlayCommand()
    if isinstance(command, v2.PauseCommand):
        return PauseCommand()
    if isinstance(command, v2.NextCommand):
        return NextTrackCommand()
    if isinstance(command, v2.PrevCommand):
        return PreviousTrackCommand(force=command.force)
    if isinstance(command, v2.SeekCommand):
        return SeekCommand(command.position_ms)

    return None


def _decode_settings(command: object) -> Optional[Command]:
    if isinstance(command, v2.SetRepeatModeCommand):
        if command.repeat_mode is v2.RepeatMode.UNRECOGNIZED:
            raise _reject(f'Неизвестный режим повтора Ynison v2: {command.to_dict()["repeat_mode"]}')

        return SetRepeatCommand(decode_repeat_mode(command.repeat_mode))
    if isinstance(command, v2.SetShuffleModeCommand):
        if command.shuffle_mode is v2.ShuffleMode.UNRECOGNIZED:
            raise _reject(f'Неизвестный режим shuffle Ynison v2: {command.to_dict()["shuffle_mode"]}')

        return SetShuffleCommand(command.shuffle_mode is v2.ShuffleMode.SHUFFLE_MODE_ON)
    if isinstance(command, v2.SetPlaybackSpeedCommand):
        if not is_valid_speed(command.speed):
            raise _reject(f'Недопустимая скорость Ynison v2: {command.speed}')

        return SetSpeedCommand(command.speed)
    if isinstance(command, v2.PerformPlaybackRequestCommand):
        return decode_start(command)

    return None


def _decode_queue_edit(command: object) -> Optional[Command]:
    if isinstance(command, v2.PlayItemCommand):
        return PlayIndexCommand(command.index)
    if isinstance(command, v2.AddTracksToQueueCommand):
        return _decode_add_tracks(command)
    if isinstance(command, v2.MovePlayableInQueueCommand):
        return MoveItemCommand(command.source_index, command.destination_index)
    if isinstance(command, v2.RemovePlayableFromQueueCommand):
        return RemoveItemsCommand(tuple(command.indices))

    return None


def _encode_add_tracks(command: AddTracksCommand) -> v2.AddTracksToQueueCommand:
    sources = {_get_source(item, command.source) for item in command.items}

    if len(sources) > 1:
        raise YnisonUnsupportedError('Ynison v2 добавляет за один раз треки только из одного источника')

    return v2.AddTracksToQueueCommand(
        tracks=[encode_track_id(item) for item in command.items],
        insert_index=command.at,
        track_source=encode_source(next(iter(sources), Source())),
    )


def _get_source(item: QueueItem, default: Optional[Source]) -> Source:
    source = item.with_source(default).source
    if source is None:
        return Source(analytics=item.analytics)

    return replace(source, analytics=item.analytics) if item.analytics != Analytics() else source


def _decode_add_tracks(message: v2.AddTracksToQueueCommand) -> AddTracksCommand:
    source = decode_source(message.track_source)
    items: Tuple[QueueItem, ...] = tuple(
        replace(decode_track_id(track), analytics=source.analytics) for track in message.tracks
    )

    return AddTracksCommand(items, message.insert_index, decode_item_source(source))
