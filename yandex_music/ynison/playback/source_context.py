import enum


class SourceContext(enum.IntEnum):
    """Место в приложении, из которого взят трек.

    Attributes:
        DEFAULT: Напрямую из сущности: альбома, плейлиста или артиста.
        USER_TRACKS: Раздел «Треки» в коллекции.
        DOWNLOADED_TRACKS: Скачанные треки.
        SEARCH: Поиск.
        MUSIC_HISTORY: История прослушивания.
        MUSIC_HISTORY_SEARCH: Поиск по истории прослушивания.
        ARTIST_MY_COLLECTION: Артист в коллекции пользователя.
        ARTIST_FAMILIAR_FROM_WAVE: Артист, знакомый по волне.
        SIMILAR_TRACKS: Похожие треки.
    """

    DEFAULT = 0
    USER_TRACKS = 1
    DOWNLOADED_TRACKS = 2
    SEARCH = 3
    MUSIC_HISTORY = 4
    MUSIC_HISTORY_SEARCH = 5
    ARTIST_MY_COLLECTION = 6
    ARTIST_FAMILIAR_FROM_WAVE = 7
    SIMILAR_TRACKS = 8
