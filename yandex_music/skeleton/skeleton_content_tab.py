from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, LandingItem


@model
class SkeletonContentTab(YandexMusicModel):
    """Класс, представляющий вкладку с содержимым.

    Note:
        Для вкладок страницы заполняются `subtitle` и `covers`, для вкладок коллекции заполняются `type` и `items`.
        Известные значения поля `type`: `album_tab`, `presaved_album_tab`, `liked_playlist_tab`, `created_playlist_tab`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор вкладки.
        type (:obj:`str`, optional): Тип вкладки.
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        covers (:obj:`list` из :obj:`str`, optional): Ссылки на обложки.
        items (:obj:`list` из :obj:`yandex_music.LandingItem`, optional): Элементы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    type: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    covers: Optional[List[str]] = None
    items: Optional[List['LandingItem']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.type, self.title, self.items)
