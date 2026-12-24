from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import (
        ClientType,
        RecapBlock,
        RecapCollageImage,
        RecapImage,
        RecapLayout,
        RecapStatsItem,
        RecapText,
    )


@model
class RecapContentData(YandexMusicModel):
    """Класс, представляющий данные содержимого слайда итогов.

    Note:
        Набор заполненных полей зависит от типа содержимого.

    Attributes:
        vertical_alignment (:obj:`str`, optional): Вертикальное выравнивание.
        blocks (:obj:`list` из :obj:`yandex_music.RecapBlock`, optional): Блоки.
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        image (:obj:`yandex_music.RecapImage`, optional): Изображение.
        overlay_image (:obj:`str`, optional): Ссылка на изображение поверх основного.
        header (:obj:`str`, optional): Заголовок статистики.
        layout (:obj:`yandex_music.RecapLayout`, optional): Раскладка.
        show_order (:obj:`bool`, optional): Показывать ли порядковые номера.
        items (:obj:`list` из :obj:`yandex_music.RecapStatsItem`, optional): Строки статистики.
        texts (:obj:`list` из :obj:`yandex_music.RecapText`, optional): Тексты коллажа.
        images (:obj:`list` из :obj:`yandex_music.RecapCollageImage`, optional): Изображения коллажа.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    vertical_alignment: Optional[str] = None
    blocks: Optional[List['RecapBlock']] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    image: Optional['RecapImage'] = None
    overlay_image: Optional[str] = None
    header: Optional[str] = None
    layout: Optional['RecapLayout'] = None
    show_order: Optional[bool] = None
    items: Optional[List['RecapStatsItem']] = None
    texts: Optional[List['RecapText']] = None
    images: Optional[List['RecapCollageImage']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.subtitle, self.header, self.blocks)
