from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PromoCodeActivation(YandexMusicModel):
    """Класс, представляющий состояние активации промокода.

    Note:
        Известные значения поля ``status``: ``COMPLETED``, ``FAILED``, ``IN_PROGRESS``.

    Attributes:
        variant_tag (:obj:`str`, optional): Метка варианта активации.
        status (:obj:`str`, optional): Статус активации.
        error_code (:obj:`str`, optional): Код ошибки.
        error_description (:obj:`str`, optional): Описание ошибки.
        error_is_retryable (:obj:`bool`, optional): Можно ли повторить активацию после ошибки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    variant_tag: Optional[str] = None
    status: Optional[str] = None
    error_code: Optional[str] = None
    error_description: Optional[str] = None
    error_is_retryable: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.variant_tag, self.status)
