from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CatalogueBanner(YandexMusicModel):
    """Класс, представляющий баннер каталога.

    Attributes:
        text (:obj:`str`, optional): Текст.
        button_text (:obj:`str`, optional): Текст кнопки.
        url (:obj:`str`, optional): Ссылка.
        url_scheme (:obj:`str`, optional): Ссылка для мобильного приложения.
        block_entity_data_id (:obj:`str`, optional): Уникальный идентификатор данных сущности в блоке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    text: Optional[str] = None
    button_text: Optional[str] = None
    url: Optional[str] = None
    url_scheme: Optional[str] = None
    block_entity_data_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.text, self.url)
