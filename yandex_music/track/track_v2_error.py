from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class TrackV2Error(YandexMusicModel):
    """Класс, представляющий ошибку получения трека.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор трека.
        error (:obj:`str`, optional): Причина ошибки, например `not-found`.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    error: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.id,
            self.error,
        )
