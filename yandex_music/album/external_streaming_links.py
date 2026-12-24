from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, ExternalStreamingLink


@model
class ExternalStreamingLinks(YandexMusicModel):
    """Класс, представляющий ссылки на альбом во внешних стриминговых сервисах.

    Attributes:
        album_id (:obj:`int`, optional): Уникальный идентификатор альбома.
        links (:obj:`list` из :obj:`yandex_music.ExternalStreamingLink`, optional): Ссылки на альбом.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album_id: Optional[int] = None
    links: Optional[List['ExternalStreamingLink']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.album_id, self.links)
