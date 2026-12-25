from typing import TYPE_CHECKING, List, Optional

from typing_extensions import override

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, ConcertFeedItemData, JSONType


def _wrap_concerts(data: 'JSONType') -> 'JSONType':
    if not isinstance(data, list):
        return data

    return [{'concert': item} if isinstance(item, dict) and 'concert' not in item else item for item in data]


@model
class SkeletonConcerts(YandexMusicModel):
    """Класс, представляющий блок скелетона с концертами.

    Note:
        Концерты без цены приходят без вложенности. Они приводятся к общему виду, поле `min_price` остаётся пустым.

    Attributes:
        concerts (:obj:`list` из :obj:`yandex_music.ConcertFeedItemData`, optional): Концерты и минимальные цены
            билетов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    concerts: Optional[List['ConcertFeedItemData']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.concerts,)

    @classmethod
    @override
    def de_json(cls, data: 'JSONType', client: 'ClientType') -> Optional['SkeletonConcerts']:
        """Десериализация объекта.

        Args:
            data (:obj:`dict`): Поля и значения десериализуемого объекта.
            client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.SkeletonConcerts`: Блок скелетона с концертами.
        """
        if not cls.is_dict_model_data(data):
            return None

        cls_data = cls.cleanup_data(data, client)
        cls_data['concerts'] = _wrap_concerts(cls_data.get('concerts'))

        return cls.construct(cls.de_nested(cls_data, client), client)
