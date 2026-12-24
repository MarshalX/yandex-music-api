##################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/non_music.py. DON'T EDIT IT BY HANDS #
##################################################################################################

from typing import TYPE_CHECKING, Any, Dict, Optional, Union

from yandex_music import (
    AlbumChart,
    Bookshelf,
    BookshelfOverview,
    Catalogue,
    CategoryAlbums,
    ContinueListen,
    EditorialAlbums,
    EditorialPlaylists,
    NewEpisodes,
    NonMusicAbout,
    NonMusicEpisodeAbout,
)
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class NonMusicMixin(ClientBase):
    """Книги и подкасты.

    Миксин для методов, связанных с аудиокнигами и подкастами.
    """

    _request: 'Request'

    @log
    def non_music_catalogue(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Catalogue]:
        """Получение каталога книг и подкастов.

        Note:
            Уникальные идентификаторы категорий находятся в сущностях типа `category`.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Catalogue` | :obj:`None`: Каталог или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/catalogue'

        result = self._request.get(url, *args, **kwargs)

        return Catalogue.de_json(result, self)

    @log
    def non_music_category(
        self,
        category_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Catalogue]:
        """Получение категории каталога книг и подкастов.

        Note:
            Известные значения `category_id`: `AUDIOBOOKS_MENU`, `PODCASTS_MENU`.

        Args:
            category_id (:obj:`str`): Уникальный идентификатор категории.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Catalogue` | :obj:`None`: Категория или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/category/{category_id}'

        result = self._request.get(url, *args, **kwargs)

        return Catalogue.de_json(result, self)

    @log
    def non_music_category_albums(
        self,
        category_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[CategoryAlbums]:
        """Получение списка альбомов категории.

        Note:
            Ответ содержит только уникальные идентификаторы альбомов.

        Args:
            category_id (:obj:`str`): Уникальный идентификатор категории.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.CategoryAlbums` | :obj:`None`: Альбомы категории или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/category/{category_id}/albums'

        result = self._request.get(url, *args, **kwargs)

        return CategoryAlbums.de_json(result, self)

    @log
    def non_music_editorial_albums(
        self,
        category_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[EditorialAlbums]:
        """Получение редакционной подборки альбомов.

        Note:
            Ответ содержит только уникальные идентификаторы альбомов.

        Args:
            category_id (:obj:`str`): Уникальный идентификатор подборки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.EditorialAlbums` | :obj:`None`: Подборка альбомов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/editorial/album/{category_id}'

        result = self._request.get(url, *args, **kwargs)

        return EditorialAlbums.de_json(result, self)

    @log
    def non_music_editorial_playlists(
        self,
        category_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[EditorialPlaylists]:
        """Получение редакционной подборки плейлистов.

        Note:
            Ответ содержит только уникальные идентификаторы плейлистов.

        Args:
            category_id (:obj:`str`): Уникальный идентификатор подборки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.EditorialPlaylists` | :obj:`None`: Подборка плейлистов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/editorial/playlist/{category_id}'

        result = self._request.get(url, *args, **kwargs)

        return EditorialPlaylists.de_json(result, self)

    @log
    def non_music_liked(
        self,
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Bookshelf]:
        """Получение книжной полки с понравившимся.

        Args:
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Bookshelf` | :obj:`None`: Книжная полка или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/bookshelf/liked'

        params: Dict[str, Any] = {'page': page, 'pageSize': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return Bookshelf.de_json(result, self)

    @log
    def non_music_recently_played(
        self,
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Bookshelf]:
        """Получение недавно прослушанных книг и подкастов.

        Args:
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Bookshelf` | :obj:`None`: Книжная полка или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/bookshelf/recently-played'

        params: Dict[str, Any] = {'page': page, 'pageSize': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return Bookshelf.de_json(result, self)

    @log
    def non_music_new_episodes(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[NewEpisodes]:
        """Получение новых выпусков подкастов.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.NewEpisodes` | :obj:`None`: Новые выпуски или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/new-episodes'

        result = self._request.get(url, *args, **kwargs)

        return NewEpisodes.de_json(result, self)

    @log
    def podcasts_chart(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[AlbumChart]:
        """Получение чарта подкастов.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AlbumChart` | :obj:`None`: Чарт подкастов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/chart/podcasts'

        result = self._request.get(url, *args, **kwargs)

        return AlbumChart.de_json(result, self)

    @log
    def podcasts_chart_category(
        self,
        category_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[AlbumChart]:
        """Получение чарта подкастов по категории.

        Note:
            Для неизвестной категории API возвращает общий чарт.

        Args:
            category_id (:obj:`str`): Уникальный идентификатор категории, например `comedy`.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AlbumChart` | :obj:`None`: Чарт подкастов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/chart/podcasts/category/{category_id}'

        result = self._request.get(url, *args, **kwargs)

        return AlbumChart.de_json(result, self)

    @log
    def non_music_bookshelf(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[BookshelfOverview]:
        """Получение обзора книжной полки.

        Note:
            Полные списки блоков возвращают методы `non_music_liked` и `non_music_recently_played`.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.BookshelfOverview` | :obj:`None`: Обзор книжной полки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/bookshelf'

        result = self._request.get(url, *args, **kwargs)

        return BookshelfOverview.de_json(result, self)

    @log
    def non_music_continue_listen(
        self,
        type_: str = 'ALL',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ContinueListen]:
        """Получение блока продолжения прослушивания.

        Note:
            Структура поля `last_played` может отличаться от описанной.

        Args:
            type_ (:obj:`str`, optional): Тип содержимого.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ContinueListen` | :obj:`None`: Блок продолжения прослушивания или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing-blocks/non-music/continue-listen'

        params = {'type': type_}

        result = self._request.get(url, params, *args, **kwargs)

        return ContinueListen.de_json(result, self)

    @log
    def non_music_compilation(
        self,
        compilation_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[EditorialAlbums]:
        """Получение подборки альбомов.

        Note:
            Ответ содержит только уникальные идентификаторы альбомов.

            Структура ответа может отличаться от описанной.

        Args:
            compilation_id (:obj:`str`): Уникальный идентификатор подборки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.EditorialAlbums` | :obj:`None`: Подборка альбомов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/compilations/{compilation_id}'

        result = self._request.get(url, *args, **kwargs)

        return EditorialAlbums.de_json(result, self)

    @log
    def non_music_book_about(
        self,
        album_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[NonMusicAbout]:
        """Получение описания книги.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.NonMusicAbout` | :obj:`None`: Описание книги или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/blocks/books/{album_id}/about'

        result = self._request.get(url, *args, **kwargs)

        return NonMusicAbout.de_json(result, self)

    @log
    def non_music_podcast_about(
        self,
        album_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[NonMusicAbout]:
        """Получение описания подкаста.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.NonMusicAbout` | :obj:`None`: Описание подкаста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/blocks/podcasts/{album_id}/about'

        result = self._request.get(url, *args, **kwargs)

        return NonMusicAbout.de_json(result, self)

    @log
    def non_music_episode_about(
        self,
        track_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[NonMusicEpisodeAbout]:
        """Получение описания выпуска подкаста.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор выпуска.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.NonMusicEpisodeAbout` | :obj:`None`: Описание выпуска или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/non-music/blocks/podcasts/episodes/{track_id}/about'

        result = self._request.get(url, *args, **kwargs)

        return NonMusicEpisodeAbout.de_json(result, self)

    @log
    def albums_chart(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[AlbumChart]:
        """Получение чарта альбомов.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AlbumChart` | :obj:`None`: Чарт альбомов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/chart/albums'

        result = self._request.get(url, *args, **kwargs)

        return AlbumChart.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`non_music_catalogue`
    nonMusicCatalogue = non_music_catalogue
    #: Псевдоним для :attr:`non_music_category`
    nonMusicCategory = non_music_category
    #: Псевдоним для :attr:`non_music_category_albums`
    nonMusicCategoryAlbums = non_music_category_albums
    #: Псевдоним для :attr:`non_music_editorial_albums`
    nonMusicEditorialAlbums = non_music_editorial_albums
    #: Псевдоним для :attr:`non_music_editorial_playlists`
    nonMusicEditorialPlaylists = non_music_editorial_playlists
    #: Псевдоним для :attr:`non_music_liked`
    nonMusicLiked = non_music_liked
    #: Псевдоним для :attr:`non_music_recently_played`
    nonMusicRecentlyPlayed = non_music_recently_played
    #: Псевдоним для :attr:`non_music_new_episodes`
    nonMusicNewEpisodes = non_music_new_episodes
    #: Псевдоним для :attr:`podcasts_chart`
    podcastsChart = podcasts_chart
    #: Псевдоним для :attr:`podcasts_chart_category`
    podcastsChartCategory = podcasts_chart_category
    #: Псевдоним для :attr:`non_music_bookshelf`
    nonMusicBookshelf = non_music_bookshelf
    #: Псевдоним для :attr:`non_music_continue_listen`
    nonMusicContinueListen = non_music_continue_listen
    #: Псевдоним для :attr:`non_music_compilation`
    nonMusicCompilation = non_music_compilation
    #: Псевдоним для :attr:`non_music_book_about`
    nonMusicBookAbout = non_music_book_about
    #: Псевдоним для :attr:`non_music_podcast_about`
    nonMusicPodcastAbout = non_music_podcast_about
    #: Псевдоним для :attr:`non_music_episode_about`
    nonMusicEpisodeAbout = non_music_episode_about
    #: Псевдоним для :attr:`albums_chart`
    albumsChart = albums_chart
