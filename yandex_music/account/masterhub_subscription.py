from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class MasterhubSubscription(YandexMusicModel):
    """Класс, представляющий подписку из :class:`yandex_music.Masterhub`.

    Note:
        Поля подписки пока неизвестны, поэтому объект пустой. Их структура попадает в отчёт о расхождении модели
        с API, если у клиента включён ``report_unknown_fields``.

    Attributes:
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    client: Optional['ClientType'] = None
