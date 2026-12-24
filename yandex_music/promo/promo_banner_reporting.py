from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PromoBannerReporting(YandexMusicModel):
    """Класс, представляющий учёт нажатий на рекламный баннер.

    Attributes:
        click_url (:obj:`str`, optional): Ссылка для учёта нажатия.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    click_url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.click_url,)
