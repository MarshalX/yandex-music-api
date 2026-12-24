########################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/search_playlist.py. DON'T EDIT IT BY HANDS #
########################################################################################################

from typing import TYPE_CHECKING, Any, Optional, Union

from yandex_music import PlaylistSearchTracks
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class SearchPlaylistMixin(ClientBase):
    """Поиск в плейлисте.

    Миксин для методов, связанных с поиском внутри плейлиста.
    """

    _request: 'Request'

    @log
    def playlist_search_tracks(
        self,
        kind: Union[str, int],
        text: str,
        user_id: Optional[Union[str, int]] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[PlaylistSearchTracks]:
        """Поиск треков внутри плейлиста.

        Args:
            kind (:obj:`str` | :obj:`int`): Уникальный идентификатор плейлиста.
            text (:obj:`str`): Текст запроса.
            user_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор владельца плейлиста. Если не указан,
                используется ID текущего пользователя.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PlaylistSearchTracks` | :obj:`None`: Найденные треки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        if user_id is None and self.account_uid is not None:
            user_id = self.account_uid

        url = f'{self.base_url}/search-playlist/{user_id}/{kind}'

        result = self._request.get(url, {'part': text}, *args, **kwargs)

        return PlaylistSearchTracks.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`playlist_search_tracks`
    playlistSearchTracks = playlist_search_tracks
