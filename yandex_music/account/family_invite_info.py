from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class FamilyInviteInfo(YandexMusicModel):
    """Класс, представляющий информацию о приглашении в семейную подписку.

    Attributes:
        name (:obj:`str`, optional): Имя пригласившего пользователя.
        avatar_url (:obj:`str`, optional): Ссылка на аватар пригласившего пользователя.
        has_plus (:obj:`bool`, optional): Есть ли у пригласившего пользователя подписка, к которой можно присоединиться.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    name: Optional[str] = None
    avatar_url: Optional[str] = None
    has_plus: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.name, self.avatar_url)
