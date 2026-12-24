from typing import TYPE_CHECKING, List, Optional

from typing_extensions import override

from yandex_music import Like, YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, JSONType, Pager


@model
class LikedAlbumsPage(YandexMusicModel):
    """Класс, представляющий страницу понравившихся альбомов.

    Attributes:
        albums (:obj:`list` из :obj:`yandex_music.Like`, optional): Альбомы с отметкой "Мне нравится".
        pager (:obj:`yandex_music.Pager`, optional): Пагинатор.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    albums: Optional[List['Like']] = None
    pager: Optional['Pager'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.albums, self.pager)

    @classmethod
    @override
    def de_json(cls, data: 'JSONType', client: 'ClientType') -> Optional['LikedAlbumsPage']:
        """Десериализация объекта.

        Args:
            data (:obj:`dict`): Поля и значения десериализуемого объекта.
            client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.LikedAlbumsPage`: Страница с отметками "Мне нравится".
        """
        if not cls.is_dict_model_data(data):
            return None

        cls_data = cls.de_nested(cls.cleanup_data(data, client), client, exclude=('albums',))
        cls_data['albums'] = Like.de_list(cls_data.get('albums'), client, 'album')

        return cls.construct(cls_data, client)
