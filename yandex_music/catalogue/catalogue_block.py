from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import CatalogueBlockEntity, ClientType


@model
class CatalogueBlock(YandexMusicModel):
    """Класс, представляющий блок каталога.

    Note:
        Известные значения поля `type`: `continue-listen`, `bookmate-banner`, `editorial-playlists`, `categories-tab`,
        `promotions`, `album-chart`, `playlist-with-tracks`, `menu-tab`, `recently-played`, `radio`, `menu`,
        `client-widget`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор блока.
        title (:obj:`str`, optional): Заголовок.
        description (:obj:`str`, optional): Описание.
        type (:obj:`str`, optional): Тип блока.
        type_for_from (:obj:`str`, optional): Откуда начато воспроизведение.
        view_all_url (:obj:`str`, optional): Ссылка на полный список.
        view_all_url_scheme (:obj:`str`, optional): Ссылка на полный список для мобильного приложения.
        entities (:obj:`list` из :obj:`yandex_music.CatalogueBlockEntity`, optional): Содержимое блока.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    type_for_from: Optional[str] = None
    view_all_url: Optional[str] = None
    view_all_url_scheme: Optional[str] = None
    entities: Optional[List['CatalogueBlockEntity']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.type, self.title)
