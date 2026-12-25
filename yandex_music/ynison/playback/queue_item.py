from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Optional

from yandex_music.ynison.playback.analytics import Analytics
from yandex_music.ynison.playback.item_type import ItemType
from yandex_music.ynison.playback.source import Source

if TYPE_CHECKING:
    from yandex_music import Track


@dataclass(frozen=True)
class QueueItem:
    """Класс, представляющий элемент очереди.

    Один трек может встречаться в очереди несколько раз, поэтому конкретное вхождение
    определяет индекс, а не идентификатор.

    Attributes:
        id (:obj:`str`): Идентификатор трека, клипа или потока.
        album_id (:obj:`str`, optional): Идентификатор альбома трека.
        type (:obj:`yandex_music.ynison.playback.ItemType`): Тип элемента.
        title (:obj:`str`): Название. Пустая строка, если протокол его не передаёт.
        cover_url (:obj:`str`, optional): Ссылка на обложку. Может содержать плейсхолдер размера.
        batch_id (:obj:`str`, optional): Идентификатор пачки рекомендаций волны.
        source (:obj:`yandex_music.ynison.playback.Source`, optional): Источник, из которого взят элемент.
        analytics (:obj:`yandex_music.ynison.playback.Analytics`): Метки для отчётов.
        duration_ms (:obj:`int`): Длительность в миллисекундах, если известна заранее. По протоколу не передаётся.
        raw (:obj:`object`, optional): Исходное сообщение протокола. Нужно, чтобы вернуть серверу неизвестные поля.
    """

    id: str
    album_id: Optional[str] = None
    type: ItemType = ItemType.TRACK
    title: str = ''
    cover_url: Optional[str] = None
    batch_id: Optional[str] = None
    source: Optional[Source] = None
    analytics: Analytics = field(default_factory=Analytics)
    duration_ms: int = field(default=0, compare=False)
    raw: Optional[object] = field(default=None, repr=False, compare=False)

    @classmethod
    def from_track(cls, track: 'Track', source: Optional[Source] = None) -> 'QueueItem':
        """Создаёт элемент очереди из трека, полученного через API.

        Args:
            track: Трек.
            source: Источник, из которого взят трек.

        Returns:
            :obj:`yandex_music.ynison.playback.QueueItem`: Элемент очереди.
        """
        album_id = track.albums[0].id if len(track.albums) > 0 else None

        return cls(
            id=str(track.id),
            album_id=str(album_id) if album_id is not None else None,
            title=track.title if track.title is not None else '',
            cover_url=track.cover_uri,
            source=source,
            duration_ms=track.duration_ms if track.duration_ms is not None else 0,
        )

    def with_source(self, source: Optional[Source]) -> 'QueueItem':
        """Возвращает элемент с заданным источником, если своего у него нет.

        Args:
            source: Источник по умолчанию.

        Returns:
            :obj:`yandex_music.ynison.playback.QueueItem`: Элемент с источником.
        """
        if source is None or self.source is not None:
            return self

        return replace(self, source=source)
