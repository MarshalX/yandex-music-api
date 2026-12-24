from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ArtistPlayerInfo, ClientType


@model
class ArtistsPlayerInfo(YandexMusicModel):
    """Класс, представляющий информацию об артистах для плеера.

    Attributes:
        items (:obj:`list` из :obj:`yandex_music.ArtistPlayerInfo`, optional): Информация об артистах.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    items: Optional[List['ArtistPlayerInfo']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.items,)
