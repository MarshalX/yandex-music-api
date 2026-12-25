from typing import TYPE_CHECKING, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Playlist, PlaylistId, Tag


@model
class TagResult(YandexMusicModel):
    """Класс, представляющий тег и его плейлисты.

    Attributes:
        ids (:obj:`list` из :obj:`yandex_music.PlaylistId`): Уникальные идентификаторы плейлистов тега.
        tag (:obj:`yandex_music.Tag`, optional): Тег. Может не приходить в ответе
            (:func:`yandex_music.Client.tags`).
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    ids: List['PlaylistId']
    tag: Optional['Tag'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.tag, self.ids)

    @property
    def playlist_ids(self) -> List[str]:
        """:obj:`list` из :obj:`str`: Полные идентификаторы плейлистов тега."""
        return [playlist_id.playlist_id for playlist_id in self.ids]

    def fetch_playlists(self) -> List['Playlist']:
        """Сокращение.

        Note:
            У полученных плейлистов нет списка треков, см. :func:`yandex_music.Playlist.fetch_tracks`.

        Сокращение для::

            client.playlists_list(playlist_ids)
        """
        assert self.valid_client(self.client)
        if len(self.ids) == 0:
            return []

        playlist_ids: List[Union[str, int]] = [*self.playlist_ids]
        return self.client.playlists_list(playlist_ids)

    async def fetch_playlists_async(self) -> List['Playlist']:
        """Сокращение.

        Note:
            У полученных плейлистов нет списка треков, см. :func:`yandex_music.Playlist.fetch_tracks_async`.

        Сокращение для::

            await client.playlists_list(playlist_ids)
        """
        assert self.valid_async_client(self.client)
        if len(self.ids) == 0:
            return []

        playlist_ids: List[Union[str, int]] = [*self.playlist_ids]
        return await self.client.playlists_list(playlist_ids)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`playlist_ids`
    playlistIds = playlist_ids
    #: Псевдоним для :attr:`fetch_playlists`
    fetchPlaylists = fetch_playlists
    #: Псевдоним для :attr:`fetch_playlists_async`
    fetchPlaylistsAsync = fetch_playlists_async
