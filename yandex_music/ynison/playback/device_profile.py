from dataclasses import dataclass

from yandex_music.ynison.playback.connection_type import ConnectionType
from yandex_music.ynison.playback.device_type import DeviceType

_MAX_VOLUME_STEPS = 1000


@dataclass(frozen=True)
class DeviceProfile:
    """Класс, представляющий описание своего устройства для других клиентов.

    Attributes:
        title (:obj:`str`): Название, которое увидят другие клиенты.
        type (:obj:`yandex_music.ynison.playback.DeviceType`): Тип устройства.
        app_name (:obj:`str`): Название приложения.
        app_version (:obj:`str`): Версия приложения.
        volume (:obj:`float`): Громкость при подключении от `0.0` до `1.0`.
        volume_steps (:obj:`int`): Число делений шкалы громкости от `0` до `1000`. `0` запрещает менять
            громкость с других устройств.
        can_be_player (:obj:`bool`): Может ли устройство играть звук.
        can_be_remote_controller (:obj:`bool`): Может ли устройство быть пультом.
        connection_type (:obj:`yandex_music.ynison.playback.ConnectionType`): Тип подключения.
    """

    title: str
    type: DeviceType = DeviceType.WEB
    app_name: str = 'yandex-music'
    app_version: str = ''
    volume: float = 1.0
    volume_steps: int = 100
    can_be_player: bool = True
    can_be_remote_controller: bool = True
    connection_type: ConnectionType = ConnectionType.STANDARD

    def __post_init__(self) -> None:
        if not 0.0 <= self.volume <= 1.0:
            raise ValueError('Громкость должна быть от 0.0 до 1.0')

        if not 0 <= self.volume_steps <= _MAX_VOLUME_STEPS:
            raise ValueError(f'Число делений громкости должно быть от 0 до {_MAX_VOLUME_STEPS}')
