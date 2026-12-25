from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonViewAllAction


@model
class SkeletonPromotion(YandexMusicModel):
    """Класс, представляющий промо в блоке скелетона.

    Attributes:
        feature_id (:obj:`str`, optional): Уникальный идентификатор промо.
        heading (:obj:`str`, optional): Надзаголовок.
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        image_url (:obj:`str`, optional): Ссылка на изображение.
        adv_disclaimer (:obj:`str`, optional): Рекламный дисклеймер.
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    feature_id: Optional[str] = None
    heading: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    image_url: Optional[str] = None
    adv_disclaimer: Optional[str] = None
    action: Optional['SkeletonViewAllAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.feature_id, self.title)
