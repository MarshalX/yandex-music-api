from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class NonMusicEpisodeAbout(YandexMusicModel):
    """Класс, представляющий описание выпуска подкаста.

    Attributes:
        short_description (:obj:`str`, optional): Краткое описание.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    short_description: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.short_description,)
