from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WaveShareLink(YandexMusicModel):
    """Класс, представляющий идентификатор ссылки на волну.

    Note:
        Ссылка для пользователя имеет вид `https://music.yandex.ru/myvibe/{share_id}`.

    Attributes:
        share_id (:obj:`str`, optional): Уникальный идентификатор ссылки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    share_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.share_id,)
