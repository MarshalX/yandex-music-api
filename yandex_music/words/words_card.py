from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WordsAnalyticPayload, WordsCardAction, WordsCardSource


@model
class WordsCard(YandexMusicModel):
    """Класс, представляющий карточку со словами о треке.

    Note:
        Известные значения поля `tags`: `DONATION`, `CONCERT`, `FACT`, `LUMEN`, `PERSONAL`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор карточки.
        text (:obj:`str`, optional): Текст.
        tags (:obj:`list` из :obj:`str`, optional): Теги.
        action (:obj:`yandex_music.WordsCardAction`, optional): Действие.
        actions (:obj:`list` из :obj:`yandex_music.WordsCardSource`, optional): Ссылки карточки.
        sources (:obj:`list` из :obj:`yandex_music.WordsCardSource`, optional): Источники.
        big_card_ids (:obj:`list` из :obj:`str`, optional): Уникальные идентификаторы больших карточек.
        analytic_payload (:obj:`yandex_music.WordsAnalyticPayload`, optional): Данные для аналитики.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    text: Optional[str] = None
    tags: Optional[List[str]] = None
    action: Optional['WordsCardAction'] = None
    actions: Optional[List['WordsCardSource']] = None
    sources: Optional[List['WordsCardSource']] = None
    big_card_ids: Optional[List[str]] = None
    analytic_payload: Optional['WordsAnalyticPayload'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.text)
