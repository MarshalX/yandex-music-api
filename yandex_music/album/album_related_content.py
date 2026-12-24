from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import AlbumRelatedContentBlock, ClientType


@model
class AlbumRelatedContent(YandexMusicModel):
    """Класс, представляющий связанные с альбомом материалы.

    Attributes:
        blocks (:obj:`list` из :obj:`yandex_music.AlbumRelatedContentBlock`, optional): Блоки связанных материалов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    blocks: Optional[List['AlbumRelatedContentBlock']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.blocks,)
