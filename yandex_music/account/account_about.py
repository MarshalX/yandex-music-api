from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class AccountAbout(YandexMusicModel):
    """Класс, представляющий краткую информацию об аккаунте.

    Attributes:
        uid (:obj:`int`, optional): Уникальный идентификатор пользователя.
        login (:obj:`str`, optional): Логин.
        email (:obj:`str`, optional): Адрес электронной почты.
        public_id (:obj:`str`, optional): Публичный идентификатор пользователя.
        public_name (:obj:`str`, optional): Публичное имя.
        avatar_id (:obj:`str`, optional): Идентификатор аватара.
        has_plus (:obj:`bool`, optional): Есть ли подписка Плюс.
        has_music_subscription (:obj:`bool`, optional): Есть ли подписка на Музыку.
        is_child (:obj:`bool`, optional): Является ли аккаунт детским.
        service_available (:obj:`bool`, optional): Доступен ли сервис.
        geo_region_iso (:obj:`str`, optional): Код региона по геолокации.
        user_session_region_iso (:obj:`str`, optional): Код региона сессии пользователя.
        options (:obj:`list` из :obj:`str`, optional): Подключённые опции подписки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    uid: Optional[int] = None
    login: Optional[str] = None
    email: Optional[str] = None
    public_id: Optional[str] = None
    public_name: Optional[str] = None
    avatar_id: Optional[str] = None
    has_plus: Optional[bool] = None
    has_music_subscription: Optional[bool] = None
    is_child: Optional[bool] = None
    service_available: Optional[bool] = None
    geo_region_iso: Optional[str] = None
    user_session_region_iso: Optional[str] = None
    options: Optional[List[str]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.uid,)
