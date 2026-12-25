"""Модель PlayerCommand."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import STRING, first_set, wire
from yandex_music.ynison.models.v2.add_tracks_to_queue_command import AddTracksToQueueCommand
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.move_playable_in_queue_command import MovePlayableInQueueCommand
from yandex_music.ynison.models.v2.next_command import NextCommand
from yandex_music.ynison.models.v2.pause_command import PauseCommand
from yandex_music.ynison.models.v2.perform_playback_request_command import PerformPlaybackRequestCommand
from yandex_music.ynison.models.v2.play_command import PlayCommand
from yandex_music.ynison.models.v2.play_item_command import PlayItemCommand
from yandex_music.ynison.models.v2.prev_command import PrevCommand
from yandex_music.ynison.models.v2.remove_playable_from_queue_command import RemovePlayableFromQueueCommand
from yandex_music.ynison.models.v2.seek_command import SeekCommand
from yandex_music.ynison.models.v2.set_playback_speed_command import SetPlaybackSpeedCommand
from yandex_music.ynison.models.v2.set_repeat_mode_command import SetRepeatModeCommand
from yandex_music.ynison.models.v2.set_shuffle_mode_command import SetShuffleModeCommand


@dataclass
class PlayerCommand(YnisonV2Message):
    """Команда управления плеером.

    Отправляется пассивным клиентом на сервер. Сервер пересылает команду на активное устройство. Активное устройство
    обрабатывает команду и отправляет PlayerStateCommand с результатом. После структурного изменения очереди активное
    устройство обновляет shuffle-перестановку и индексы current/live так, чтобы итоговое состояние удовлетворяло
    инвариантам очереди. Если элемент, на который указывал индекс, остался в очереди, индекс должен продолжить указывать
    на то же вхождение.

    Attributes:
        play (:obj:`yandex_music.ynison.models.v2.PlayCommand`, optional):
            Начать воспроизведение (после паузы). Входит в oneof ``command``.
        pause (:obj:`yandex_music.ynison.models.v2.PauseCommand`, optional):
            Поставить на паузу. Входит в oneof ``command``.
        next (:obj:`yandex_music.ynison.models.v2.NextCommand`, optional): Следующий трек. Входит в oneof ``command``.
        prev (:obj:`yandex_music.ynison.models.v2.PrevCommand`, optional): Предыдущий трек. Входит в oneof ``command``.
        seek (:obj:`yandex_music.ynison.models.v2.SeekCommand`, optional):
            Перемотка на указанную позицию. Входит в oneof ``command``.
        play_item (:obj:`yandex_music.ynison.models.v2.PlayItemCommand`, optional):
            Воспроизвести трек по индексу в очереди. Входит в oneof ``command``.
        set_repeat_mode (:obj:`yandex_music.ynison.models.v2.SetRepeatModeCommand`, optional):
            Установить режим повтора. Входит в oneof ``command``.
        set_shuffle_mode (:obj:`yandex_music.ynison.models.v2.SetShuffleModeCommand`, optional):
            Установить режим шаффла. Входит в oneof ``command``.
        set_playback_speed (:obj:`yandex_music.ynison.models.v2.SetPlaybackSpeedCommand`, optional):
            Установить скорость воспроизведения. Входит в oneof ``command``.
        add_tracks_to_queue (:obj:`yandex_music.ynison.models.v2.AddTracksToQueueCommand`, optional):
            Добавить треки в очередь. Входит в oneof ``command``.
        move_in_queue (:obj:`yandex_music.ynison.models.v2.MovePlayableInQueueCommand`, optional):
            Переместить плеяблы в очереди. Входит в oneof ``command``.
        remove_from_queue (:obj:`yandex_music.ynison.models.v2.RemovePlayableFromQueueCommand`, optional):
            Удалить плеяблы из очереди. Входит в oneof ``command``.
        perform_playback_request (:obj:`yandex_music.ynison.models.v2.PerformPlaybackRequestCommand`, optional):
            Запуск нового воспроизведения. Входит в oneof ``command``.
        expected_revision (:obj:`str`): Ревизия состояния плеера, к которой применяется команда.
    """

    play: Optional[PlayCommand] = field(default=None, metadata=wire(MessageCodec(PlayCommand), oneof='command'))
    pause: Optional[PauseCommand] = field(default=None, metadata=wire(MessageCodec(PauseCommand), oneof='command'))
    next: Optional[NextCommand] = field(default=None, metadata=wire(MessageCodec(NextCommand), oneof='command'))
    prev: Optional[PrevCommand] = field(default=None, metadata=wire(MessageCodec(PrevCommand), oneof='command'))
    seek: Optional[SeekCommand] = field(default=None, metadata=wire(MessageCodec(SeekCommand), oneof='command'))
    play_item: Optional[PlayItemCommand] = field(
        default=None, metadata=wire(MessageCodec(PlayItemCommand), oneof='command')
    )
    set_repeat_mode: Optional[SetRepeatModeCommand] = field(
        default=None, metadata=wire(MessageCodec(SetRepeatModeCommand), oneof='command')
    )
    set_shuffle_mode: Optional[SetShuffleModeCommand] = field(
        default=None, metadata=wire(MessageCodec(SetShuffleModeCommand), oneof='command')
    )
    set_playback_speed: Optional[SetPlaybackSpeedCommand] = field(
        default=None, metadata=wire(MessageCodec(SetPlaybackSpeedCommand), oneof='command')
    )
    add_tracks_to_queue: Optional[AddTracksToQueueCommand] = field(
        default=None, metadata=wire(MessageCodec(AddTracksToQueueCommand), oneof='command')
    )
    move_in_queue: Optional[MovePlayableInQueueCommand] = field(
        default=None, metadata=wire(MessageCodec(MovePlayableInQueueCommand), oneof='command')
    )
    remove_from_queue: Optional[RemovePlayableFromQueueCommand] = field(
        default=None, metadata=wire(MessageCodec(RemovePlayableFromQueueCommand), oneof='command')
    )
    perform_playback_request: Optional[PerformPlaybackRequestCommand] = field(
        default=None, metadata=wire(MessageCodec(PerformPlaybackRequestCommand), oneof='command')
    )
    expected_revision: str = field(default='', metadata=wire(STRING))

    @property
    def command(
        self,
    ) -> Optional[
        Union[
            PlayCommand,
            PauseCommand,
            NextCommand,
            PrevCommand,
            SeekCommand,
            PlayItemCommand,
            SetRepeatModeCommand,
            SetShuffleModeCommand,
            SetPlaybackSpeedCommand,
            AddTracksToQueueCommand,
            MovePlayableInQueueCommand,
            RemovePlayableFromQueueCommand,
            PerformPlaybackRequestCommand,
        ]
    ]:
        """Заполненное поле из oneof ``command``.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(
            self.play,
            self.pause,
            self.next,
            self.prev,
            self.seek,
            self.play_item,
            self.set_repeat_mode,
            self.set_shuffle_mode,
            self.set_playback_speed,
            self.add_tracks_to_queue,
            self.move_in_queue,
            self.remove_from_queue,
            self.perform_playback_request,
        )
