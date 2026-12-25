import enum


class SourceType(enum.Enum):
    """Тип источника воспроизведения.

    Attributes:
        UNSPECIFIED: Не указан: набор треков без общей сущности.
        ALBUM: Альбом.
        PLAYLIST: Плейлист.
        ARTIST: Артист.
        WAVE: Волна.
        SIMILAR_TRACKS: Треки, похожие на заданный.
        GENERATIVE: Поток нейромузыки.
        FM_RADIO: FM-радио.
        VIDEO_CLIPS: Видеоклипы.
    """

    UNSPECIFIED = 'unspecified'
    ALBUM = 'album'
    PLAYLIST = 'playlist'
    ARTIST = 'artist'
    WAVE = 'wave'
    SIMILAR_TRACKS = 'similar_tracks'
    GENERATIVE = 'generative'
    FM_RADIO = 'fm_radio'
    VIDEO_CLIPS = 'video_clips'
