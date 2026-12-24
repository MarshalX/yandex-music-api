from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, NewEpisodesBlock


@model
class NewEpisodes(YandexMusicModel):
    """Класс, представляющий новые выпуски подкастов.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        blocks (:obj:`list` из :obj:`yandex_music.NewEpisodesBlock`, optional): Блоки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    blocks: Optional[List['NewEpisodesBlock']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.blocks)
