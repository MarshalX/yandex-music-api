#########################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/children_landing.py. DON'T EDIT IT BY HANDS #
#########################################################################################################

from typing import TYPE_CHECKING, Any, Dict, Optional

from yandex_music import Catalogue, CategoryAlbums, EditorialAlbums, EditorialPlaylists, LandingItems
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class ChildrenLandingMixin(ClientBase):
    """Детский раздел.

    Миксин для методов, связанных с детским разделом и детской коллекцией.
    """

    _request: 'Request'

    @log
    def children_landing_catalogue(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Catalogue]:
        """Получение каталога детского раздела.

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
        url = f'{self.base_url}/children-landing/catalogue'

        result = self._request.get(url, *args, **kwargs)

        return Catalogue.de_json(result, self)

    @log
    def children_landing_category(
        self,
        category_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Catalogue]:
        """Получение категории каталога детского раздела.

        Note:
            Известные значения `category_id`: `fairytales`, `podcasts`, `songs`.

        Args:
            category_id (:obj:`str`): Уникальный идентификатор категории.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Catalogue` | :obj:`None`: Категория или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/children-landing/category/{category_id}'

        result = self._request.get(url, *args, **kwargs)

        return Catalogue.de_json(result, self)

    @log
    def children_landing_editorial_albums(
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
        url = f'{self.base_url}/children-landing/editorial/album/{category_id}'

        result = self._request.get(url, *args, **kwargs)

        return EditorialAlbums.de_json(result, self)

    @log
    def children_landing_editorial_playlists(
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
        url = f'{self.base_url}/children-landing/editorial/playlist/{category_id}'

        result = self._request.get(url, *args, **kwargs)

        return EditorialPlaylists.de_json(result, self)

    @log
    def kids_liked_albums(
        self,
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[LandingItems]:
        """Получение понравившихся альбомов из детской коллекции.

        Note:
            Структура элементов может отличаться от описанной.

        Args:
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingItems` | :obj:`None`: Элементы с пагинатором или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing-blocks/collection/kids/albums-liked'

        params: Dict[str, Any] = {'page': page, 'pageSize': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return LandingItems.de_json(result, self)

    @log
    def kids_liked_playlists(
        self,
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[LandingItems]:
        """Получение понравившихся плейлистов из детской коллекции.

        Note:
            Структура элементов может отличаться от описанной.

        Args:
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingItems` | :obj:`None`: Элементы с пагинатором или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing-blocks/collection/kids/playlists-liked'

        params: Dict[str, Any] = {'page': page, 'pageSize': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return LandingItems.de_json(result, self)

    @log
    def kids_liked_tracks(
        self,
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[LandingItems]:
        """Получение понравившихся треков из детской коллекции.

        Args:
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingItems` | :obj:`None`: Элементы с пагинатором или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing-blocks/collection/kids/tracks-liked'

        params: Dict[str, Any] = {'page': page, 'pageSize': page_size}

        result = self._request.get(url, params, *args, **kwargs)

        return LandingItems.de_json(result, self)

    @log
    def children_landing_category_albums(
        self,
        category_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[CategoryAlbums]:
        """Получение списка альбомов категории.

        Note:
            Ответ содержит только уникальные идентификаторы альбомов.

            Структура ответа может отличаться от описанной.

        Args:
            category_id (:obj:`str`): Уникальный идентификатор категории.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.CategoryAlbums` | :obj:`None`: Альбомы категории или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/children-landing/category/{category_id}/albums'

        result = self._request.get(url, *args, **kwargs)

        return CategoryAlbums.de_json(result, self)

    @log
    def children_landing_compilation(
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
        url = f'{self.base_url}/children-landing/compilations/{compilation_id}'

        result = self._request.get(url, *args, **kwargs)

        return EditorialAlbums.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`children_landing_catalogue`
    childrenLandingCatalogue = children_landing_catalogue
    #: Псевдоним для :attr:`children_landing_category`
    childrenLandingCategory = children_landing_category
    #: Псевдоним для :attr:`children_landing_editorial_albums`
    childrenLandingEditorialAlbums = children_landing_editorial_albums
    #: Псевдоним для :attr:`children_landing_editorial_playlists`
    childrenLandingEditorialPlaylists = children_landing_editorial_playlists
    #: Псевдоним для :attr:`kids_liked_albums`
    kidsLikedAlbums = kids_liked_albums
    #: Псевдоним для :attr:`kids_liked_playlists`
    kidsLikedPlaylists = kids_liked_playlists
    #: Псевдоним для :attr:`kids_liked_tracks`
    kidsLikedTracks = kids_liked_tracks
    #: Псевдоним для :attr:`children_landing_category_albums`
    childrenLandingCategoryAlbums = children_landing_category_albums
    #: Псевдоним для :attr:`children_landing_compilation`
    childrenLandingCompilation = children_landing_compilation
