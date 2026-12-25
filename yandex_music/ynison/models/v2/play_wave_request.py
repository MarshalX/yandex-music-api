"""Модель PlayWaveRequest."""

from dataclasses import dataclass, field
from typing import List, Optional, Union

from yandex_music.ynison.models.v2._codec import STRING, EnumCodec, RepeatedCodec, first_set, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.repeat_mode import RepeatMode
from yandex_music.ynison.models.v2.shuffle_mode import ShuffleMode
from yandex_music.ynison.models.v2.start_from_index import StartFromIndex
from yandex_music.ynison.models.v2.start_from_last_playable import StartFromLastPlayable
from yandex_music.ynison.models.v2.start_from_recommended_track import StartFromRecommendedTrack
from yandex_music.ynison.models.v2.track import Track


@dataclass
class PlayWaveRequest(YnisonV2Message):
    """Запуск волны.

    Attributes:
        seeds (:obj:`list` из :obj:`str`): Список сидов станции.
        playable_list (:obj:`list` из :obj:`yandex_music.ynison.models.v2.Track`):
            Треки в оригинальном порядке (до shuffle/repeat).
        recommended_playables (:obj:`list` из :obj:`yandex_music.ynison.models.v2.Track`): Рекомендованные треки.
        start_from_index (:obj:`yandex_music.ynison.models.v2.StartFromIndex`, optional):
            Начать с трека по индексу в playable_list. Входит в oneof ``start_type``.
        start_from_last_playable (:obj:`yandex_music.ynison.models.v2.StartFromLastPlayable`, optional):
            Начать с последнего трека в playable_list. Входит в oneof ``start_type``.
        start_from_recommended_track (:obj:`yandex_music.ynison.models.v2.StartFromRecommendedTrack`, optional):
            Начать с первого рекомендованного трека. Входит в oneof ``start_type``.
        repeat_mode (:obj:`yandex_music.ynison.models.v2.RepeatMode`): Режим повтора.
        shuffle_mode (:obj:`yandex_music.ynison.models.v2.ShuffleMode`): Режим шаффла.
    """

    seeds: List[str] = field(default_factory=list, metadata=wire(RepeatedCodec(STRING)))
    playable_list: List[Track] = field(default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(Track))))
    recommended_playables: List[Track] = field(default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(Track))))
    start_from_index: Optional[StartFromIndex] = field(
        default=None, metadata=wire(MessageCodec(StartFromIndex), oneof='start_type')
    )
    start_from_last_playable: Optional[StartFromLastPlayable] = field(
        default=None, metadata=wire(MessageCodec(StartFromLastPlayable), oneof='start_type')
    )
    start_from_recommended_track: Optional[StartFromRecommendedTrack] = field(
        default=None, metadata=wire(MessageCodec(StartFromRecommendedTrack), oneof='start_type')
    )
    repeat_mode: RepeatMode = field(
        default=RepeatMode.REPEAT_MODE_NONE_BY_DEFAULT, metadata=wire(EnumCodec(RepeatMode))
    )
    shuffle_mode: ShuffleMode = field(
        default=ShuffleMode.SHUFFLE_MODE_OFF_BY_DEFAULT, metadata=wire(EnumCodec(ShuffleMode))
    )

    @property
    def start_type(self) -> Optional[Union[StartFromIndex, StartFromLastPlayable, StartFromRecommendedTrack]]:
        """Заполненное поле из oneof ``start_type``.

        Определяет, с какого трека начать воспроизведение.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(self.start_from_index, self.start_from_last_playable, self.start_from_recommended_track)
