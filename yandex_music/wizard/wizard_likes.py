from typing import TYPE_CHECKING, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WizardProgress


@model
class WizardLikes(YandexMusicModel):
    """Класс, представляющий выбранных исполнителей и прогресс выбора.

    Attributes:
        liked_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Идентификаторы выбранных исполнителей.
        progress (:obj:`yandex_music.WizardProgress`, optional): Прогресс выбора.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    liked_artists: Optional[List[Union[str, int]]] = None
    progress: Optional['WizardProgress'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.liked_artists, self.progress)
