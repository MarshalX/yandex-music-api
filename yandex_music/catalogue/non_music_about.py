from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, ContentRestrictions, Cover, NonMusicAboutArtist


@model
class NonMusicAbout(YandexMusicModel):
    """Класс, представляющий описание книги или подкаста.

    Note:
        Поле `artists` заполняется для книг, поле `likes_count` для подкастов.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        description (:obj:`str`, optional): Описание.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        likes_count (:obj:`int`, optional): Количество лайков.
        content_warning (:obj:`str`, optional): Предупреждение о содержимом.
        content_restrictions (:obj:`yandex_music.ContentRestrictions`, optional): Ограничения контента.
        artists (:obj:`list` из :obj:`yandex_music.NonMusicAboutArtist`, optional): Исполнители.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    description: Optional[str] = None
    cover: Optional['Cover'] = None
    likes_count: Optional[int] = None
    content_warning: Optional[str] = None
    content_restrictions: Optional['ContentRestrictions'] = None
    artists: Optional[List['NonMusicAboutArtist']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.description)
