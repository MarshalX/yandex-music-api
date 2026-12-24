from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class UgcUpload(YandexMusicModel):
    """Класс, представляющий адреса для загрузки собственного трека.

    Attributes:
        post_target (:obj:`str`, optional): Ссылка для загрузки файла.
        poll_result (:obj:`str`, optional): Ссылка для проверки обработки.
        ugc_track_id (:obj:`str`, optional): Уникальный идентификатор будущего трека.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    post_target: Optional[str] = None
    poll_result: Optional[str] = None
    ugc_track_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.post_target, self.poll_result, self.ugc_track_id)
