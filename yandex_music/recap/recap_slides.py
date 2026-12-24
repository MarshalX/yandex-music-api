from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapLogos, RecapSlide


@model
class RecapSlides(YandexMusicModel):
    """Класс, представляющий итоги прослушивания в виде слайдов.

    Attributes:
        logo (:obj:`str`, optional): Ссылка на логотип.
        logos (:obj:`yandex_music.RecapLogos`, optional): Логотипы.
        is_stories (:obj:`bool`, optional): Показываются ли слайды как истории.
        slides (:obj:`list` из :obj:`yandex_music.RecapSlide`, optional): Слайды.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    logo: Optional[str] = None
    logos: Optional['RecapLogos'] = None
    is_stories: Optional[bool] = None
    slides: Optional[List['RecapSlide']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.logo, self.slides)
