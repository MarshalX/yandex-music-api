from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WheelItemData


@model
class WheelItem(YandexMusicModel):
    """Класс, представляющий элемент колеса.

    Note:
        Известные значения поля `type`: `ALBUM`, `WAVE`, `PROMO_LINK`, `SETTING`, `NON_MUSIC`.

        Известные значения поля `style`: `DEFAULT`, `CONTROL`, `CONTROL_ACCENT`, `MULTIVIBE`, `PROMO`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор элемента.
        type (:obj:`str`, optional): Тип элемента.
        style (:obj:`str`, optional): Стиль отображения.
        description (:obj:`str`, optional): Описание.
        data (:obj:`yandex_music.WheelItemData`, optional): Данные элемента.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    type: Optional[str] = None
    style: Optional[str] = None
    description: Optional[str] = None
    data: Optional['WheelItemData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.type)
