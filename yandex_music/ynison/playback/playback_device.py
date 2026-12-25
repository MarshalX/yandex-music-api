from dataclasses import dataclass, field

from yandex_music.ynison.playback.device_type import DeviceType
from yandex_music.ynison.playback.state_version import StateVersion


@dataclass(frozen=True)
class PlaybackDevice:
    """Класс, представляющий устройство в сессии Ynison.

    Attributes:
        id (:obj:`str`): Идентификатор устройства.
        title (:obj:`str`): Название.
        type (:obj:`yandex_music.ynison.playback.DeviceType`): Тип.
        app_name (:obj:`str`): Название приложения.
        app_version (:obj:`str`): Версия приложения.
        can_be_player (:obj:`bool`): Может ли устройство играть звук.
        can_be_remote_controller (:obj:`bool`): Может ли устройство быть пультом.
        can_be_volume_controlled (:obj:`bool`): Можно ли менять громкость с других устройств.
        volume (:obj:`float`): Громкость от `0.0` до `1.0`.
        is_offline (:obj:`bool`): Отключено ли устройство от Ynison.
        volume_version (:obj:`yandex_music.ynison.playback.StateVersion`): Версия последнего изменения громкости.
    """

    id: str
    title: str = ''
    type: DeviceType = DeviceType.UNSPECIFIED
    app_name: str = ''
    app_version: str = ''
    can_be_player: bool = False
    can_be_remote_controller: bool = False
    can_be_volume_controlled: bool = False
    volume: float = 0.0
    is_offline: bool = False
    volume_version: StateVersion = field(default_factory=StateVersion, compare=False)
