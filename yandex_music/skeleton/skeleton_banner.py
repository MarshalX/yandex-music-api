from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonViewAllAction


@model
class SkeletonBanner(YandexMusicModel):
    """Класс, представляющий баннер в блоке скелетона.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор баннера.
        text (:obj:`str`, optional): Текст.
        button_text (:obj:`str`, optional): Текст кнопки.
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    text: Optional[str] = None
    button_text: Optional[str] = None
    action: Optional['SkeletonViewAllAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id,)
