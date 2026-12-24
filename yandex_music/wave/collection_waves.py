from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionWaveItem


@model
class CollectionWaves(YandexMusicModel):
    """Класс, представляющий страницу волн в коллекции.

    Note:
        На последней странице `next_page_token` отсутствует.

    Attributes:
        content (:obj:`list` из :obj:`yandex_music.CollectionWaveItem`, optional): Волны и комнаты.
        next_page_token (:obj:`str`, optional): Токен следующей страницы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    content: Optional[List['CollectionWaveItem']] = None
    next_page_token: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.content, self.next_page_token)
