from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class MainPageAnimation(YandexMusicModel):
    """Класс, представляющий анимацию коммуникации на главной странице.

    Note:
        Известные значения поля ``repeat_mode``: ``loop``, ``once``.

        Известные значения поля ``launch_policy``: ``every_show``, ``once_per_session``.

    Attributes:
        url (:obj:`str`, optional): Ссылка на анимацию.
        repeat_mode (:obj:`str`, optional): Режим повтора.
        launch_policy (:obj:`str`, optional): Условие запуска.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    url: Optional[str] = None
    repeat_mode: Optional[str] = None
    launch_policy: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.url,)
