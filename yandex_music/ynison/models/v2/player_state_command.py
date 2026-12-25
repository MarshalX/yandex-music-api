"""Модель PlayerStateCommand."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import first_set, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.player_options import PlayerOptions
from yandex_music.ynison.models.v2.player_state import PlayerState
from yandex_music.ynison.models.v2.player_state_version import PlayerStateVersion
from yandex_music.ynison.models.v2.playing_status import PlayingStatus


@dataclass
class PlayerStateCommand(YnisonV2Message):
    """Команда обновления состояния от активного клиента.

    Attributes:
        update_playing_status (:obj:`yandex_music.ynison.models.v2.PlayingStatus`, optional):
            Обновился статус воспроизведения. Входит в oneof ``command``.
        update_options (:obj:`yandex_music.ynison.models.v2.PlayerOptions`, optional):
            Обновились настройки воспроизведения. Входит в oneof ``command``.
        update_state (:obj:`yandex_music.ynison.models.v2.PlayerState`, optional):
            Обновилось всё состояние плеера. Обновление может быть вызвано изменением текущего индекса воспроизведения,
            добавлением трека, полной сменой очереди и тд. Входит в oneof ``command``.
        version (:obj:`yandex_music.ynison.models.v2.PlayerStateVersion`, optional):
            Версия полного состояния после применения update.
    """

    update_playing_status: Optional[PlayingStatus] = field(
        default=None, metadata=wire(MessageCodec(PlayingStatus), oneof='command')
    )
    update_options: Optional[PlayerOptions] = field(
        default=None, metadata=wire(MessageCodec(PlayerOptions), oneof='command')
    )
    update_state: Optional[PlayerState] = field(default=None, metadata=wire(MessageCodec(PlayerState), oneof='command'))
    version: Optional[PlayerStateVersion] = field(default=None, metadata=wire(MessageCodec(PlayerStateVersion)))

    @property
    def command(self) -> Optional[Union[PlayingStatus, PlayerOptions, PlayerState]]:
        """Заполненное поле из oneof ``command``.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(self.update_playing_status, self.update_options, self.update_state)
