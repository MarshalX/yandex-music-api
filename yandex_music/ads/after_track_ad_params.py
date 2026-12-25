from typing import TYPE_CHECKING, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class AfterTrackAdParams(YandexMusicModel):
    """Класс, представляющий параметры для рекламного модуля.

    Note:
        По этим параметрам рекламный модуль Яндекса загружает ролик. Библиотека сам ролик не загружает.

    Attributes:
        partner_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор площадки для аудиорекламы.
        video_partner_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор площадки для видеорекламы.
        category_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор категории рекламы.
        page_ref (:obj:`str`, optional): Ссылка на ссылающуюся страницу.
        target_ref (:obj:`str`, optional): Ссылка на целевую страницу.
        other_params (:obj:`str`, optional): Другие параметры.
        ad_volume (:obj:`int`, optional): Громкость воспроизводимой рекламы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    partner_id: Optional[Union[str, int]] = None
    video_partner_id: Optional[Union[str, int]] = None
    category_id: Optional[Union[str, int]] = None
    page_ref: Optional[str] = None
    target_ref: Optional[str] = None
    other_params: Optional[str] = None
    ad_volume: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.partner_id, self.video_partner_id, self.category_id, self.target_ref)
