###############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/albums.py. DON'T EDIT IT BY HANDS #
###############################################################################################

from typing import TYPE_CHECKING, Any, List, Optional, Union

from yandex_music import (
    Album,
    AlbumRelatedContent,
    AlbumSimilarEntities,
    AlbumTrailer,
    ArtistDonations,
    ExternalStreamingLinks,
)
from yandex_music._client import log
from yandex_music._client._batch import _BatchMixin

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class AlbumsMixin(_BatchMixin):
    """Альбомы.

    Миксин для методов, связанных с альбомами.
    """

    _request: 'Request'

    @log
    def albums(self, album_ids: Union[List[Union[str, int]], int, str], *args: Any, **kwargs: Any) -> List[Album]:
        """Получение альбома/альбомов.

        Args:
            album_ids (:obj:`str` | :obj:`int` | :obj:`list` из :obj:`str` | :obj:`list` из :obj:`int`): Уникальный
                идентификатор альбома или альбомов.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.Album`: Альбом или альбомы.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return self._get_list('album', album_ids, *args, **kwargs)

    @log
    def albums_with_tracks(self, album_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[Album]:
        """Получение альбома по его уникальному идентификатору вместе с треками.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.Album` | :obj:`None`: Альбом или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/albums/{album_id}/with-tracks'

        result = self._request.get(url, *args, **kwargs)

        return Album.de_json(result, self)

    @log
    def albums_similar_entities(
        self, album_id: Union[str, int], *args: Any, **kwargs: Any
    ) -> Optional[AlbumSimilarEntities]:
        """Получение похожих сущностей для альбома.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AlbumSimilarEntities` | :obj:`None`: Похожие сущности или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/albums/{album_id}/similar-entities'

        result = self._request.get(url, *args, **kwargs)

        return AlbumSimilarEntities.de_json(result, self)

    @log
    def albums_trailer(self, album_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[AlbumTrailer]:
        """Получение трейлера альбома.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AlbumTrailer` | :obj:`None`: Трейлер альбома или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/albums/{album_id}/trailer'

        result = self._request.get(url, *args, **kwargs)

        return AlbumTrailer.de_json(result, self)

    @log
    def albums_related_content(
        self,
        album_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[AlbumRelatedContent]:
        """Получение связанных с альбомом материалов.

        Note:
            Данные есть у подкастов и аудиокниг. Для музыкальных альбомов ответ обычно пустой.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AlbumRelatedContent` | :obj:`None`: Связанные материалы или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/albums/{album_id}/related-content'

        result = self._request.get(url, *args, **kwargs)

        return AlbumRelatedContent.de_json(result, self)

    @log
    def albums_external_streaming_links(
        self,
        album_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ExternalStreamingLinks]:
        """Получение ссылок на альбом во внешних стриминговых сервисах.

        Note:
            Если у альбома нет таких ссылок, API может ответить кодом 404. В этом случае возникает
            исключение :class:`yandex_music.exceptions.NotFoundError`.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ExternalStreamingLinks` | :obj:`None`: Ссылки на альбом или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/albums/{album_id}/external-streaming-links'

        result = self._request.get(url, *args, **kwargs)

        return ExternalStreamingLinks.de_json(result, self)

    @log
    def albums_donation(self, album_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[ArtistDonations]:
        """Получение донатов артистам альбома.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistDonations` | :obj:`None`: Донаты артистам альбома или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/donation/albums/{album_id}'

        result = self._request.get(url, *args, **kwargs)

        return ArtistDonations.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`albums_with_tracks`
    albumsWithTracks = albums_with_tracks
    #: Псевдоним для :attr:`albums_similar_entities`
    albumsSimilarEntities = albums_similar_entities
    #: Псевдоним для :attr:`albums_trailer`
    albumsTrailer = albums_trailer
    #: Псевдоним для :attr:`albums_related_content`
    albumsRelatedContent = albums_related_content
    #: Псевдоним для :attr:`albums_external_streaming_links`
    albumsExternalStreamingLinks = albums_external_streaming_links
    #: Псевдоним для :attr:`albums_donation`
    albumsDonation = albums_donation
