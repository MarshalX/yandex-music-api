from enum import Enum


class CollectionSyncType(Enum):
    """Раздел коллекции для синхронизации.

    Attributes:
        LIKED_TRACKS (:obj:`str`): Треки с отметками.
        LIKED_ALBUMS (:obj:`str`): Альбомы с отметками.
        LIKED_ARTISTS (:obj:`str`): Исполнители с отметками.
        LIKED_CLIPS (:obj:`str`): Клипы с отметками.
        LIKED_WAVES (:obj:`str`): Волны с отметками.
        LIKED_PLAYLISTS (:obj:`str`): Понравившиеся плейлисты.
        OWN_PLAYLISTS (:obj:`str`): Собственные плейлисты.
        PRESAVED_ALBUMS (:obj:`str`): Предсохранённые альбомы.
    """

    LIKED_TRACKS = 'likedTracks'
    LIKED_ALBUMS = 'likedAlbums'
    LIKED_ARTISTS = 'likedArtists'
    LIKED_CLIPS = 'likedClips'
    LIKED_WAVES = 'likedWaves'
    LIKED_PLAYLISTS = 'likedPlaylists'
    OWN_PLAYLISTS = 'ownPlaylists'
    PRESAVED_ALBUMS = 'presavedAlbums'
