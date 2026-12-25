from dataclasses import dataclass

from yandex_music.ynison.playback import DeviceProfile, StateVersion


@dataclass(frozen=True)
class DeviceSnapshot:
    """Класс, представляющий своё устройство в момент подключения.

    Attributes:
        id (:obj:`str`): Идентификатор устройства.
        profile (:obj:`yandex_music.ynison.playback.DeviceProfile`): Описание устройства.
        volume (:obj:`float`): Текущая громкость от `0.0` до `1.0`.
        volume_version (:obj:`yandex_music.ynison.playback.StateVersion`): Версия громкости.
        is_active (:obj:`bool`): Играет ли устройство звук.
    """

    id: str
    profile: DeviceProfile
    volume: float
    volume_version: StateVersion
    is_active: bool = False
