from dataclasses import dataclass, field
from typing import Optional, Sequence, Tuple

from yandex_music.ynison.playback.analytics import Analytics
from yandex_music.ynison.playback.source_context import SourceContext
from yandex_music.ynison.playback.source_type import SourceType


@dataclass(frozen=True)
class Source:
    """Класс, представляющий источник воспроизведения.

    Описывает, откуда взят трек или вся очередь, и что запустить методом `start`.

    Attributes:
        type (:obj:`yandex_music.ynison.playback.SourceType`): Тип источника.
        id (:obj:`str`): Идентификатор сущности. Для волны не используется.
        title (:obj:`str`): Название исходного трека для похожих треков.
        filter_id (:obj:`str`, optional): Фильтр плейлиста, если играют не все его треки.
        seeds (:obj:`tuple` из :obj:`str`): Сиды волны.
        context (:obj:`yandex_music.ynison.playback.SourceContext`): Место в приложении.
        is_offline (:obj:`bool`): Получен ли трек от офлайн-рекомендаций.
        analytics (:obj:`yandex_music.ynison.playback.Analytics`): Метки для отчётов.
        raw (:obj:`object`, optional): Исходное сообщение протокола. Нужно, чтобы вернуть серверу неизвестные поля.
    """

    type: SourceType = SourceType.UNSPECIFIED
    id: str = ''
    title: str = ''
    filter_id: Optional[str] = None
    seeds: Tuple[str, ...] = ()
    context: SourceContext = SourceContext.DEFAULT
    is_offline: bool = False
    analytics: Analytics = field(default_factory=Analytics)
    raw: Optional[object] = field(default=None, repr=False, compare=False)

    @classmethod
    def album(cls, album_id: str) -> 'Source':
        """Создаёт источник из альбома.

        Args:
            album_id: Идентификатор альбома.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.ALBUM, id=album_id)

    @classmethod
    def playlist(cls, playlist_id: str, filter_id: Optional[str] = None) -> 'Source':
        """Создаёт источник из плейлиста.

        Args:
            playlist_id: Идентификатор плейлиста.
            filter_id: Фильтр плейлиста.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.PLAYLIST, id=playlist_id, filter_id=filter_id)

    @classmethod
    def artist(cls, artist_id: str) -> 'Source':
        """Создаёт источник из артиста.

        Args:
            artist_id: Идентификатор артиста.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.ARTIST, id=artist_id)

    @classmethod
    def wave(cls, seeds: Sequence[str]) -> 'Source':
        """Создаёт источник из волны.

        Args:
            seeds: Сиды волны, например `user:onyourwave`.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.WAVE, seeds=tuple(seeds))

    @classmethod
    def similar_tracks(cls, track_id: str, title: str = '') -> 'Source':
        """Создаёт источник из похожих треков.

        Args:
            track_id: Идентификатор исходного трека.
            title: Название исходного трека.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.SIMILAR_TRACKS, id=track_id, title=title, context=SourceContext.SIMILAR_TRACKS)

    @classmethod
    def generative(cls, stream_name: str) -> 'Source':
        """Создаёт источник из потока нейромузыки.

        Args:
            stream_name: Название потока.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.GENERATIVE, id=stream_name)

    @classmethod
    def video_clips(cls, queue_kind: str = 'default') -> 'Source':
        """Создаёт источник из очереди видеоклипов.

        Args:
            queue_kind: Вид очереди, например `default` или `search:<идентификатор клипа>`.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.VIDEO_CLIPS, id=queue_kind)

    @classmethod
    def fm_radio(cls, stream_slug: str) -> 'Source':
        """Создаёт источник из FM-радио.

        Args:
            stream_slug: Короткое имя радиостанции.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник.
        """
        return cls(type=SourceType.FM_RADIO, id=stream_slug)
