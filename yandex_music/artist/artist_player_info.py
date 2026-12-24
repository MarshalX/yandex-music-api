from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Artist, ArtistDonationData, ClientType, Stats


@model
class ArtistPlayerInfo(YandexMusicModel):
    """Класс, представляющий информацию об артисте для плеера.

    Attributes:
        artist (:obj:`yandex_music.Artist`, optional): Артист.
        stats (:obj:`yandex_music.Stats`, optional): Статистика слушателей.
        description (:obj:`str`, optional): Описание артиста.
        donation (:obj:`yandex_music.ArtistDonationData`, optional): Данные доната артисту.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artist: Optional['Artist'] = None
    stats: Optional['Stats'] = None
    description: Optional[str] = None
    donation: Optional['ArtistDonationData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artist,)
