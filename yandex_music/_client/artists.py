################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/artists.py. DON'T EDIT IT BY HANDS #
################################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import (
    Artist,
    ArtistAbout,
    ArtistAlbums,
    ArtistClips,
    ArtistDonations,
    ArtistFamiliarYou,
    ArtistInfo,
    ArtistLinks,
    ArtistSimilar,
    ArtistSkeleton,
    ArtistsPlayerInfo,
    ArtistTracks,
    ArtistTrailer,
    BriefInfo,
    SimilarArtistsBlock,
)
from yandex_music._client import log
from yandex_music._client._batch import _BatchMixin

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class ArtistsMixin(_BatchMixin):
    """Артисты.

    Миксин для методов, связанных с артистами.
    """

    _request: 'Request'

    @log
    def artists(self, artist_ids: Union[List[Union[str, int]], int, str], *args: Any, **kwargs: Any) -> List[Artist]:
        """Получение исполнителя/исполнителей.

        Args:
            artist_ids (:obj:`str` | :obj:`int` | :obj:`list` из :obj:`str` | :obj:`list` из :obj:`int`): Уникальный
                идентификатор исполнителя или исполнителей.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.Artist`: Исполнитель или исполнители.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return self._get_list('artist', artist_ids, *args, **kwargs)

    @log
    def artists_brief_info(self, artist_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[BriefInfo]:
        """Получение информации об артисте.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор исполнителя.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.BriefInfo` | :obj:`None`: Информация об артисте или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/brief-info'

        result = self._request.get(url, *args, **kwargs)

        return BriefInfo.de_json(result, self)

    @log
    def artists_tracks(
        self,
        artist_id: Union[str, int],
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistTracks]:
        """Получение треков артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество треков на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistsTracks` | :obj:`None`: Страница списка треков артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/tracks'

        params = {'page': page, 'page-size': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return ArtistTracks.de_json(result, self)

    @log
    def artists_direct_albums(
        self,
        artist_id: Union[str, int],
        page: int = 0,
        page_size: int = 20,
        sort_by: str = 'year',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistAlbums]:
        """Получение альбомов артиста.

        Note:
            Известные значения для `sort_by`: `year`, `rating`.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество альбомов на странице.
            sort_by (:obj:`str`, optional): Параметр для сортировки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistAlbums` | :obj:`None`: Страница списка альбомов артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/direct-albums'

        params = {'sort-by': sort_by, 'page': page, 'page-size': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return ArtistAlbums.de_json(result, self)

    @log
    def artists_similar(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistSimilar]:
        """Получение похожих артистов.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistSimilar` | :obj:`None`: Похожие артисты или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/similar'

        result = self._request.get(url, *args, **kwargs)

        return ArtistSimilar.de_json(result, self)

    @log
    def artists_links(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistLinks]:
        """Получение ссылок на страницы артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistLinks` | :obj:`None`: Ссылки на страницы артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/artist-links'

        result = self._request.get(url, *args, **kwargs)

        return ArtistLinks.de_json(result, self)

    @log
    def artists_also_albums(
        self,
        artist_id: Union[str, int],
        page: int = 0,
        page_size: int = 20,
        sort_by: str = 'year',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistAlbums]:
        """Получение сборников и альбомов, в которых участвовал артист.

        Note:
            Известные значения для `sort_by`: `year`, `rating`.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество альбомов на странице.
            sort_by (:obj:`str`, optional): Параметр для сортировки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistAlbums` | :obj:`None`: Страница списка альбомов артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/also-albums'

        params = {'sort-by': sort_by, 'page': page, 'page-size': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return ArtistAlbums.de_json(result, self)

    @log
    def artists_discography_albums(
        self,
        artist_id: Union[str, int],
        page: int = 0,
        page_size: int = 20,
        sort_by: str = 'year',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistAlbums]:
        """Получение дискографии артиста.

        Note:
            Известные значения для `sort_by`: `year`, `rating`.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество альбомов на странице.
            sort_by (:obj:`str`, optional): Параметр для сортировки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistAlbums` | :obj:`None`: Страница списка дискографии артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/discography-albums'

        params = {'sort-by': sort_by, 'page': page, 'page-size': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return ArtistAlbums.de_json(result, self)

    @log
    def artists_safe_direct_albums(
        self,
        artist_id: Union[str, int],
        sort_by: str = 'year',
        sort_order: str = 'desc',
        limit: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistAlbums]:
        """Получение безопасных альбомов артиста.

        Note:
            Известные значения для `sort_by`: `year`, `rating`.
            Известные значения для `sort_order`: `asc`, `desc`.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            sort_by (:obj:`str`, optional): Параметр для сортировки.
            sort_order (:obj:`str`, optional): Порядок сортировки.
            limit (:obj:`int`, optional): Количество альбомов.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistAlbums` | :obj:`None`: Список альбомов артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/safe-direct-albums'

        params = {'sort-by': sort_by, 'sort-order': sort_order, 'limit': limit}

        result = self._request.get(url, params, *args, **kwargs)

        return ArtistAlbums.de_json(result, self)

    @log
    def artists_track_ids(
        self,
        artist_id: Union[str, int],
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> List[str]:
        """Получение идентификаторов треков артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество треков на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`str`: Список идентификаторов треков.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/track-ids'

        params = {'page': page, 'page-size': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        if isinstance(result, list):
            return [track_id for track_id in result if isinstance(track_id, str)]

        return []

    @log
    def artists_about(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistAbout]:
        """Получение информации «Об артисте».

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistAbout` | :obj:`None`: Информация «Об артисте» или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/about-artist'

        result = self._request.get(url, *args, **kwargs)

        return ArtistAbout.de_json(result, self)

    @log
    def artists_clips(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistClips]:
        """Получение клипов артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistClips` | :obj:`None`: Клипы артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/blocks/artist-clips'

        result = self._request.get(url, *args, **kwargs)

        return ArtistClips.de_json(result, self)

    @log
    def artists_donation(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistDonations]:
        """Получение информации о донатах артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistDonations` | :obj:`None`: Информация о донатах артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/blocks/artist-donation'

        result = self._request.get(url, *args, **kwargs)

        return ArtistDonations.de_json(result, self)

    @log
    def artists_info(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistInfo]:
        """Получение подробной информации об артисте.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistInfo` | :obj:`None`: Подробная информация об артисте или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/info'

        result = self._request.get(url, *args, **kwargs)

        return ArtistInfo.de_json(result, self)

    @log
    def artists_skeleton(
        self,
        artist_id: Union[str, int],
        skeleton_id: str = 'web-artist-default',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistSkeleton]:
        """Получение скелетона страницы артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            skeleton_id (:obj:`str`, optional): Идентификатор скелетона.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistSkeleton` | :obj:`None`: Скелетон страницы артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/skeletons/{skeleton_id}'

        result = self._request.get(url, *args, **kwargs)

        return ArtistSkeleton.de_json(result, self)

    @log
    def artists_trailer(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistTrailer]:
        """Получение трейлера артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistTrailer` | :obj:`None`: Трейлер артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/trailer'

        result = self._request.get(url, *args, **kwargs)

        return ArtistTrailer.de_json(result, self)

    @log
    def artists_familiar_you(
        self,
        artist_id: Union[str, int],
        wave_tracks_limit: Optional[int] = None,
        collection_tracks_limit: Optional[int] = None,
        collection_albums_limit: Optional[int] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistFamiliarYou]:
        """Получение знакомых пользователю треков и альбомов артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            wave_tracks_limit (:obj:`int`, optional): Максимальное количество треков из волны.
            collection_tracks_limit (:obj:`int`, optional): Максимальное количество треков из коллекции.
            collection_albums_limit (:obj:`int`, optional): Максимальное количество альбомов из коллекции.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistFamiliarYou` | :obj:`None`: Знакомые материалы артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/familiar-you'

        params: Dict[str, int] = {}
        if wave_tracks_limit is not None:
            params['waveTracksLimit'] = wave_tracks_limit
        if collection_tracks_limit is not None:
            params['collectionTracksLimit'] = collection_tracks_limit
        if collection_albums_limit is not None:
            params['collectionAlbumsLimit'] = collection_albums_limit

        result = self._request.get(url, params, *args, **kwargs)

        return ArtistFamiliarYou.de_json(result, self)

    @log
    def artists_familiar_you_info(
        self,
        artist_id: Union[str, int],
        with_wave_info: bool = True,
        with_collection_info: bool = True,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ArtistFamiliarYou]:
        """Получение количества знакомых пользователю треков и альбомов артиста.

        Note:
            В ответе заполнены только количества, без списков треков и альбомов.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            with_wave_info (:obj:`bool`, optional): Возвращать ли данные о волне.
            with_collection_info (:obj:`bool`, optional): Возвращать ли данные о коллекции.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistFamiliarYou` | :obj:`None`: Количество знакомых материалов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/familiar-you/info'

        params = {
            'withWaveInfo': str(with_wave_info).lower(),
            'withCollectionInfo': str(with_collection_info).lower(),
        }

        result = self._request.get(url, params, *args, **kwargs)

        return ArtistFamiliarYou.de_json(result, self)

    @log
    def artists_similar_block(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[SimilarArtistsBlock]:
        """Получение блока похожих артистов.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.SimilarArtistsBlock` | :obj:`None`: Блок похожих артистов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/{artist_id}/blocks/similar-artists'

        result = self._request.get(url, *args, **kwargs)

        return SimilarArtistsBlock.de_json(result, self)

    @log
    def artists_player_info(
        self,
        artist_ids: List[Union[str, int]],
        **kwargs: Any,
    ) -> Optional[ArtistsPlayerInfo]:
        """Получение информации об артистах для плеера.

        Args:
            artist_ids (:obj:`list` из :obj:`str` | :obj:`int`): Уникальные идентификаторы артистов.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ArtistsPlayerInfo` | :obj:`None`: Информация об артистах или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/artists/blocks/player-info'

        body = {'artistIds': [str(artist_id) for artist_id in artist_ids]}

        result = self._request.post(url, json=body, **kwargs)

        return ArtistsPlayerInfo.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`artists_brief_info`
    artistsBriefInfo = artists_brief_info
    #: Псевдоним для :attr:`artists_tracks`
    artistsTracks = artists_tracks
    #: Псевдоним для :attr:`artists_direct_albums`
    artistsDirectAlbums = artists_direct_albums
    #: Псевдоним для :attr:`artists_similar`
    artistsSimilar = artists_similar
    #: Псевдоним для :attr:`artists_links`
    artistsLinks = artists_links
    #: Псевдоним для :attr:`artists_also_albums`
    artistsAlsoAlbums = artists_also_albums
    #: Псевдоним для :attr:`artists_discography_albums`
    artistsDiscographyAlbums = artists_discography_albums
    #: Псевдоним для :attr:`artists_safe_direct_albums`
    artistsSafeDirectAlbums = artists_safe_direct_albums
    #: Псевдоним для :attr:`artists_track_ids`
    artistsTrackIds = artists_track_ids
    #: Псевдоним для :attr:`artists_about`
    artistsAbout = artists_about
    #: Псевдоним для :attr:`artists_clips`
    artistsClips = artists_clips
    #: Псевдоним для :attr:`artists_donation`
    artistsDonation = artists_donation
    #: Псевдоним для :attr:`artists_info`
    artistsInfo = artists_info
    #: Псевдоним для :attr:`artists_skeleton`
    artistsSkeleton = artists_skeleton
    #: Псевдоним для :attr:`artists_trailer`
    artistsTrailer = artists_trailer
    #: Псевдоним для :attr:`artists_familiar_you`
    artistsFamiliarYou = artists_familiar_you
    #: Псевдоним для :attr:`artists_familiar_you_info`
    artistsFamiliarYouInfo = artists_familiar_you_info
    #: Псевдоним для :attr:`artists_similar_block`
    artistsSimilarBlock = artists_similar_block
    #: Псевдоним для :attr:`artists_player_info`
    artistsPlayerInfo = artists_player_info
