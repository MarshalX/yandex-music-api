from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CollectionSyncPlaylistRevision(YandexMusicModel):
    """Класс, представляющий известное состояние плейлиста для синхронизации.

    Note:
        Объект отправляется в :meth:`yandex_music.Client.collection_sync`.

    Attributes:
        uid (:obj:`str`): Уникальный идентификатор владельца плейлиста.
        kind (:obj:`str`): Уникальный идентификатор плейлиста у владельца.
        revision (:obj:`int`, optional): Известная ревизия.
        snapshot (:obj:`int`, optional): Известный снимок содержимого.
        all_values_required (:obj:`bool`, optional): Вернуть ли треки, даже если ревизия актуальна. Только у собственных
            плейлистов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    uid: str
    kind: str
    revision: Optional[int] = None
    snapshot: Optional[int] = None
    all_values_required: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.uid,
            self.kind,
            self.revision,
            self.snapshot,
            self.all_values_required,
        )
