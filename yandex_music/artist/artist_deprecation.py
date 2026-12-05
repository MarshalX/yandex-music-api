from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class ArtistDeprecation(YandexMusicModel):
    """Класс, представляющий устаревшую карточку артиста.

    Attributes:
        target_artist_id (:obj:`int`, optional): Идентификатор артиста, который заменяет текущего.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    target_artist_id: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.target_artist_id,)
