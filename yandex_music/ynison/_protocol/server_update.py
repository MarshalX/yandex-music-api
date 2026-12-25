from dataclasses import dataclass
from typing import Optional, Tuple

from yandex_music.ynison._core.commands import Command
from yandex_music.ynison._protocol.player_options import PlayerOptions
from yandex_music.ynison.playback import PlaybackDevice, PlaybackStatus, Queue


@dataclass(frozen=True)
class ServerUpdate:
    """Класс, представляющий разобранный фрейм сервера.

    Поле со значением :obj:`None` означает, что фрейм не касается этой части состояния.

    Attributes:
        status (:obj:`yandex_music.ynison.playback.PlaybackStatus`, optional): Статус с версией автора.
            Позиция должна быть приведена к моменту получения фрейма.
        sent_position_ms (:obj:`int`, optional): Позиция, которую указал автор статуса. Нужна, если приведение
            зависит от часов автора: новое изменение приходит сразу, и поправка только вносит ошибку.
        queue (:obj:`yandex_music.ynison.playback.Queue`, optional): Очередь с версией автора,
            повтором и перемешиванием.
        options (:obj:`yandex_music.ynison._protocol.player_options.PlayerOptions`, optional): Повтор
            и перемешивание, если они пришли без очереди.
        devices (:obj:`tuple` из :obj:`yandex_music.ynison.playback.PlaybackDevice`, optional): Устройства.
        is_partial_devices (:obj:`bool`): Содержит ли :attr:`devices` только изменившиеся устройства.
        has_active_device (:obj:`bool`): Сообщает ли фрейм об активном устройстве.
        active_device_id (:obj:`str`, optional): Активное устройство. При :attr:`has_active_device`
            значение :obj:`None` означает, что активного устройства нет.
        is_handover (:obj:`bool`): Сообщает ли фрейм о смене активного устройства. Очередь и статус
            в нём относятся к моменту до смены.
        is_disconnect_pause (:obj:`bool`): Поставил ли паузу сам сервер из-за отключения активного устройства.
        command (:obj:`yandex_music.ynison._core.commands.Command`, optional): Команда,
            пересланная активному устройству.
        expected_revision (:obj:`str`): Версия состояния, для которой отправлена команда.
        rid (:obj:`str`): Идентификатор запроса, на который отвечает сервер. Пустая строка, если неизвестен.
        message (:obj:`object`, optional): Сообщение протокола целиком.
        player_message (:obj:`object`, optional): Сообщение с состоянием плеера.
            Попадает в :attr:`yandex_music.ynison.playback.PlaybackState.raw`.
    """

    status: Optional[PlaybackStatus] = None
    sent_position_ms: Optional[int] = None
    queue: Optional[Queue] = None
    options: Optional[PlayerOptions] = None
    devices: Optional[Tuple[PlaybackDevice, ...]] = None
    is_partial_devices: bool = False
    has_active_device: bool = False
    active_device_id: Optional[str] = None
    is_handover: bool = False
    is_disconnect_pause: bool = False
    command: Optional[Command] = None
    expected_revision: str = ''
    rid: str = ''
    message: Optional[object] = None
    player_message: Optional[object] = None
