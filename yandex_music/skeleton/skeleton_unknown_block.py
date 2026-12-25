from typing import TYPE_CHECKING, Hashable, Optional

from typing_extensions import override

from yandex_music import JSONType, YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


def _freeze(data: JSONType) -> Hashable:
    if isinstance(data, dict):
        return frozenset((key, _freeze(value)) for key, value in data.items())
    if isinstance(data, list):
        return tuple(_freeze(item) for item in data)

    return data


@model
class SkeletonUnknownBlock(YandexMusicModel):
    """Класс, представляющий содержимое блока скелетона неизвестного вида.

    Note:
        Ответ сервера хранится в поле `data` без изменений.

    Attributes:
        data (:obj:`JSONType`, optional): Содержимое блока.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    data: JSONType = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.data,)

    @override
    def __hash__(self) -> int:
        """Реализация хеш-функции на основе содержимого блока.

        Returns:
            :obj:`int`: Хеш объекта.
        """
        return hash((self.__class__, _freeze(self.data)))

    @classmethod
    @override
    def de_json(cls, data: JSONType, client: 'ClientType') -> Optional['SkeletonUnknownBlock']:
        """Десериализация объекта.

        Args:
            data (:obj:`JSONType`): Содержимое блока.
            client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.SkeletonUnknownBlock`: Содержимое блока неизвестного вида.
        """
        if data is None or data == {}:
            return None

        return cls(data=data, client=client)
