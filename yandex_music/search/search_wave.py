from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Id, WaveAgent


@model
class SearchWave(YandexMusicModel):
    """Класс, представляющий волну в результатах поиска.

    Attributes:
        id (:obj:`yandex_music.Id`, optional): Уникальный идентификатор станции.
        seeds (:obj:`list` из :obj:`str`, optional): Сиды волны.
        title (:obj:`str`, optional): Заголовок.
        sub_title (:obj:`str`, optional): Подзаголовок.
        color (:obj:`str`, optional): Цвет в формате HEX.
        image (:obj:`str`, optional): Ссылка на изображение.
        agent (:obj:`yandex_music.WaveAgent`, optional): Оформление волны.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional['Id'] = None
    seeds: Optional[List[str]] = None
    title: Optional[str] = None
    sub_title: Optional[str] = None
    color: Optional[str] = None
    image: Optional[str] = None
    agent: Optional['WaveAgent'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.seeds, self.title, self.sub_title, self.color, self.image, self.agent)
