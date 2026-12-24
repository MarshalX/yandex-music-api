from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DynamicPageContent, DynamicPageTriggerMeta


@model
class DynamicPageTrigger(YandexMusicModel):
    """Класс, представляющий триггер динамической страницы.

    Attributes:
        screen_id (:obj:`str`, optional): Уникальный идентификатор экрана.
        feedback_token (:obj:`str`, optional): Токен для отправки обратной связи.
        anchor_id (:obj:`str`, optional): Уникальный идентификатор якоря.
        data (:obj:`yandex_music.DynamicPageContent`, optional): Содержимое триггера.
        div (:obj:`yandex_music.DynamicPageContent`, optional): Содержимое триггера в первой версии API.
        meta (:obj:`yandex_music.DynamicPageTriggerMeta`, optional): Метаданные триггера.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    screen_id: Optional[str] = None
    feedback_token: Optional[str] = None
    anchor_id: Optional[str] = None
    data: Optional['DynamicPageContent'] = None
    div: Optional['DynamicPageContent'] = None
    meta: Optional['DynamicPageTriggerMeta'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.screen_id, self.feedback_token)
