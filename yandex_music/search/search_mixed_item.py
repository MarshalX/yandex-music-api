from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import (
        Album,
        Artist,
        ArtistInfo,
        ClientType,
        Clip,
        Concert,
        ConcertFeedItemData,
        Playlist,
        SearchBestAlbum,
        SearchBestArtists,
        SearchBestOverview,
        SearchBestPlaylist,
        SearchBestReleases,
        SearchBestWave,
        SearchWave,
        SimilarEntityData,
        Track,
        UpcomingAlbum,
    )


@model
class SearchMixedItem(YandexMusicModel):
    """Класс, представляющий элемент смешанных результатов поиска.

    Note:
        Заполнено поле с тем же названием, что и значение `type`. У типа `ugc_track` заполнено поле `track`.

        Используется в результатах поиска и в истории поиска. Поля `best_result_*` бывают только в лучших результатах.

    Attributes:
        type (:obj:`str`, optional): Тип элемента.
        track (:obj:`yandex_music.Track`, optional): Трек.
        album (:obj:`yandex_music.Album`, optional): Альбом.
        artist (:obj:`yandex_music.Artist`, optional): Исполнитель.
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист.
        clip (:obj:`yandex_music.Clip`, optional): Клип.
        podcast (:obj:`yandex_music.Album`, optional): Подкаст.
        podcast_episode (:obj:`yandex_music.Track`, optional): Выпуск подкаста.
        concert (:obj:`yandex_music.ConcertFeedItemData`, optional): Концерт.
        wave (:obj:`yandex_music.SearchWave`, optional): Волна.
        q2v_wave (:obj:`yandex_music.SimilarEntityData`, optional): Волна, подобранная по тексту запроса.
        best_result_track (:obj:`yandex_music.Track`, optional): Трек.
        best_result_album (:obj:`yandex_music.SearchBestAlbum`, optional): Альбом.
        best_result_recent_release (:obj:`yandex_music.SearchBestAlbum`, optional): Новый релиз.
        best_result_artist (:obj:`yandex_music.ArtistInfo`, optional): Исполнитель.
        best_result_artists_related (:obj:`yandex_music.SearchBestArtists`, optional): Похожие исполнители.
        best_result_playlist (:obj:`yandex_music.SearchBestPlaylist`, optional): Плейлист.
        best_result_clip (:obj:`yandex_music.Clip`, optional): Клип.
        best_result_concert (:obj:`yandex_music.Concert`, optional): Концерт.
        best_result_upcoming (:obj:`yandex_music.UpcomingAlbum`, optional): Предстоящий альбом.
        best_result_releases (:obj:`yandex_music.SearchBestReleases`, optional): Релизы и популярные треки.
        best_result_overview (:obj:`yandex_music.SearchBestOverview`, optional): Текстовая справка.
        best_result_wave (:obj:`yandex_music.SearchBestWave`, optional): Волна.
        best_result_podcast (:obj:`yandex_music.SearchBestAlbum`, optional): Подкаст.
        best_result_podcast_episode (:obj:`yandex_music.Track`, optional): Выпуск подкаста.
        best_result_book_chapter (:obj:`yandex_music.Track`, optional): Глава книги.
        best_result_non_music (:obj:`yandex_music.SearchBestAlbum`, optional): Подкаст или книга.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    track: Optional['Track'] = None
    album: Optional['Album'] = None
    artist: Optional['Artist'] = None
    playlist: Optional['Playlist'] = None
    clip: Optional['Clip'] = None
    podcast: Optional['Album'] = None
    podcast_episode: Optional['Track'] = None
    concert: Optional['ConcertFeedItemData'] = None
    wave: Optional['SearchWave'] = None
    q2v_wave: Optional['SimilarEntityData'] = None
    best_result_track: Optional['Track'] = None
    best_result_album: Optional['SearchBestAlbum'] = None
    best_result_recent_release: Optional['SearchBestAlbum'] = None
    best_result_artist: Optional['ArtistInfo'] = None
    best_result_artists_related: Optional['SearchBestArtists'] = None
    best_result_playlist: Optional['SearchBestPlaylist'] = None
    best_result_clip: Optional['Clip'] = None
    best_result_concert: Optional['Concert'] = None
    best_result_upcoming: Optional['UpcomingAlbum'] = None
    best_result_releases: Optional['SearchBestReleases'] = None
    best_result_overview: Optional['SearchBestOverview'] = None
    best_result_wave: Optional['SearchBestWave'] = None
    best_result_podcast: Optional['SearchBestAlbum'] = None
    best_result_podcast_episode: Optional['Track'] = None
    best_result_book_chapter: Optional['Track'] = None
    best_result_non_music: Optional['SearchBestAlbum'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.type,
            self.track,
            self.album,
            self.artist,
            self.playlist,
            self.clip,
            self.podcast,
            self.podcast_episode,
            self.concert,
            self.wave,
            self.q2v_wave,
            self.best_result_track,
            self.best_result_album,
            self.best_result_recent_release,
            self.best_result_artist,
            self.best_result_artists_related,
            self.best_result_playlist,
            self.best_result_clip,
            self.best_result_concert,
            self.best_result_upcoming,
            self.best_result_releases,
            self.best_result_overview,
            self.best_result_wave,
            self.best_result_podcast,
            self.best_result_podcast_episode,
            self.best_result_book_chapter,
            self.best_result_non_music,
        )
