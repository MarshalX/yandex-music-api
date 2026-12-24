from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, MasterhubSubscription


@model
class Masterhub(YandexMusicModel):
    """Класс, представляющий действующие и доступные подписки аккаунта.

    Attributes:
        active_subscriptions (:obj:`list` из :obj:`yandex_music.MasterhubSubscription`, optional): Действующие подписки.
        available_subscriptions (:obj:`list` из :obj:`yandex_music.MasterhubSubscription`, optional): Доступные
            подписки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    active_subscriptions: Optional[List['MasterhubSubscription']] = None
    available_subscriptions: Optional[List['MasterhubSubscription']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.active_subscriptions, self.available_subscriptions)
