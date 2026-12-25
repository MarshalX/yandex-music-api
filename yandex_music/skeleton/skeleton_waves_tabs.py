from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonWavesTab


@model
class SkeletonWavesTabs(YandexMusicModel):
    """Класс, представляющий блок скелетона с волнами по вкладкам.

    Attributes:
        waves (:obj:`list` из :obj:`yandex_music.SkeletonWavesTab`, optional): Вкладки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    waves: Optional[List['SkeletonWavesTab']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.waves,)
