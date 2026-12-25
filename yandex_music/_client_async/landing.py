from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import (
    ChartInfo,
    Feed,
    FeedPromotion,
    FeedWizardArtists,
    FeedWizardEntryBlock,
    FeedWizardGenres,
    Genre,
    InfiniteFeed,
    Landing,
    LandingItems,
    LandingList,
    PersonalTopArtists,
    PromotionPreview,
    Skeleton,
    SkeletonBlockContent,
    SkeletonSource,
    SpecialHeader,
    TagResult,
    TopByGenre,
)
from yandex_music._client_async import log
from yandex_music._client_base import ClientBase, is_dict
from yandex_music.skeleton.skeleton_block_content import de_block_content

if TYPE_CHECKING:
    from yandex_music.utils.request_async import Request


class LandingMixin(ClientBase):
    """Лендинг и фид.

    Миксин для методов, связанных с лендингом и фидом.
    """

    _request: 'Request'

    @log
    async def feed(self, *args: Any, **kwargs: Any) -> Optional[Feed]:
        """Получение потока информации (фида) подобранного под пользователя. Содержит умные плейлисты.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Feed` | :obj:`None`: Умные плейлисты пользователя или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/feed'

        result = await self._request.get(url, *args, **kwargs)

        return Feed.de_json(result, self)

    @log
    async def feed_wizard_is_passed(self, *args: Any, **kwargs: Any) -> bool:
        """Получение информации о прохождении визарда.

        Note:
            Временное событие на хэллоуин.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: Прошел ли пользователь визард или нет.
        """
        url = f'{self.base_url}/feed/wizard/is-passed'

        result = await self._request.get(url, *args, **kwargs)

        if is_dict(result):
            return bool(result.get('isWizardPassed'))
        return False

    @log
    async def landing(self, blocks: Union[str, List[str]], *args: Any, **kwargs: Any) -> Optional[Landing]:
        """Получение лендинг-страницы содержащий блоки с новыми релизами, чартами, плейлистами с новинками и т.д.

        Note:
            Поддерживаемые типы блоков: `personalplaylists`, `promotions`, `new-releases`, `new-playlists`, `mixes`,
            `chart`, `artists`, `albums`, `playlists`, `play_contexts`.

        Args:
            blocks (:obj:`str` | :obj:`list` из :obj:`str`): Блок или список блоков необходимых для выдачи.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Landing` | :obj:`None`: Лендинг-страница или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing3'
        params: Dict[str, Any] = {'blocks': blocks}

        result = await self._request.get(url, params, *args, **kwargs)

        return Landing.de_json(result, self)

    @log
    async def chart(self, chart_option: str = '', *args: Any, **kwargs: Any) -> Optional[ChartInfo]:
        """Получение чарта.

        Note:
            `chart_option` - это постфикс к запросу из поля `menu` чарта.
            Например, на сайте можно выбрать глобальный (world) чарт или российский (russia).

        Args:
            chart_option (:obj:`str` optional): Параметры чарта.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ChartInfo`: Чарт.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing3/chart'

        if chart_option != '':
            url = f'{url}/{chart_option}'

        result = await self._request.get(url, *args, **kwargs)

        return ChartInfo.de_json(result, self)

    @log
    async def new_releases(self, *args: Any, **kwargs: Any) -> Optional[LandingList]:
        """Получение полного списка всех новых релизов (альбомов).

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingList`: Список новых альбомов.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing3/new-releases'

        result = await self._request.get(url, *args, **kwargs)

        return LandingList.de_json(result, self)

    @log
    async def new_playlists(self, *args: Any, **kwargs: Any) -> Optional[LandingList]:
        """Получение полного списка всех новых плейлистов.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingList`: Список новых плейлистов.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing3/new-playlists'

        result = await self._request.get(url, *args, **kwargs)

        return LandingList.de_json(result, self)

    @log
    async def podcasts(self, *args: Any, **kwargs: Any) -> Optional[LandingList]:
        """Получение подкастов с лендинга.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingList`: Список подкастов.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing3/podcasts'

        result = await self._request.get(url, *args, **kwargs)

        return LandingList.de_json(result, self)

    @log
    async def genres(self, *args: Any, **kwargs: Any) -> List[Genre]:
        """Получение жанров музыки.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.Genre` | :obj:`None`: Жанры музыки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/genres'

        result = await self._request.get(url, *args, **kwargs)

        return list(Genre.de_list(result, self))

    @log
    async def tags(self, tag_id: str, *args: Any, **kwargs: Any) -> Optional[TagResult]:
        """Получение тега (подборки).

        Note:
            Теги есть в `MixLink` у `Landing`, а также плейлистов в `.tags`.

            У `MixLink` есть `URL`, но `tag_id` только его последняя часть.
            Например, `/tag/belarus/`. `Tag` - `belarus`.

        Args:
            tag_id (:obj:`str`): Уникальный идентификатор тега.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
           :obj:`yandex_music.TagResult`: Тег с плейлистами.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tags/{tag_id}/playlist-ids'

        result = await self._request.get(url, *args, **kwargs)

        return TagResult.de_json(result, self)

    @log
    async def landing_block_entities(
        self,
        block_id: str,
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[LandingItems]:
        """Получение содержимого блока лендинга.

        Note:
            Уникальные идентификаторы блоков находятся в скелетоне лендинга. Не все блоки поддерживают этот запрос.

        Args:
            block_id (:obj:`str`): Уникальный идентификатор блока.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingItems` | :obj:`None`: Содержимое блока или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing/block/{block_id}/entities'

        params: Dict[str, Any] = {'page': page, 'pageSize': page_size}

        result = await self._request.get(url, params, *args, **kwargs)

        return LandingItems.de_json(result, self)

    @log
    async def landing_skeleton(
        self,
        skeleton_id: str = 'main',
        show_wizard: Optional[bool] = None,
        locations: Optional[str] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Skeleton]:
        """Получение скелетона страницы.

        Note:
            Известные значения `skeleton_id`: `main`, `main_nologin`, `web_main`, `web_collection`, `non_music`, `kids`,
            `concerts`, `concert_page`, `artist_web`, `Search`.

        Args:
            skeleton_id (:obj:`str`, optional): Уникальный идентификатор скелетона.
            show_wizard (:obj:`bool`, optional): Показывать ли блок выбора любимых исполнителей.
            locations (:obj:`str`, optional): Места показа.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Skeleton` | :obj:`None`: Скелетон или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing/skeleton/{skeleton_id}'

        params: Dict[str, Any] = {}
        if show_wizard is not None:
            params['showWizard'] = str(show_wizard).lower()
        if locations is not None:
            params['locations'] = locations

        result = await self._request.get(url, params, *args, **kwargs)

        return Skeleton.de_json(result, self)

    @log
    async def skeleton_block(
        self,
        source: Union[SkeletonSource, str],
        count: Optional[int] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[SkeletonBlockContent]:
        """Получение содержимого блока скелетона.

        Note:
            Источник блока находится в поле `source` данных блока. Подходят скелетоны лендинга, исполнителя и концерта.

            Класс результата зависит от вида блока. Для неизвестного вида возвращается
            :obj:`yandex_music.SkeletonUnknownBlock` с исходными данными.

            Если в ответе есть только пустой список `items`, всегда возвращается :obj:`yandex_music.LandingItems`.

            Не все блоки учитывают `count`. Рекомендуемое количество находится в полях `count` и `count_web` источника,
            само оно не подставляется.

        Args:
            source (:obj:`yandex_music.SkeletonSource` | :obj:`str`): Источник данных блока или его URI
                (например, `/landing-blocks/recently-played`).
            count (:obj:`int`, optional): Количество элементов.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.SkeletonBlockContent` | :obj:`None`: Содержимое блока или :obj:`None`.

        Raises:
            :class:`ValueError`: Если URI не является путём относительно адреса API.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        uri = source.uri if isinstance(source, SkeletonSource) else source
        if uri is None or not uri.startswith('/') or uri.startswith('//'):
            raise ValueError('source must be a path relative to the API base URL')

        url = f'{self.base_url}{uri}'

        params: Dict[str, Any] = {}
        if count is not None:
            params['count'] = count

        result = await self._request.get(url, params, *args, **kwargs)

        return de_block_content(result, self)

    @log
    async def landing_special_header(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[SpecialHeader]:
        """Получение особой шапки лендинга.

        Note:
            Когда шапки нет, API возвращает пустой объект, а метод :obj:`None`.

            Поля модели могут отличаться от описанных.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.SpecialHeader` | :obj:`None`: Шапка лендинга или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing/special-header'

        result = await self._request.get(url, *args, **kwargs)

        return SpecialHeader.de_json(result, self)

    @log
    async def infinite_feed(
        self,
        batch_number: int = 0,
        landing_type: Optional[str] = None,
        supported_blocks: str = 'generic',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[InfiniteFeed]:
        """Получение партии бесконечной ленты.

        Args:
            batch_number (:obj:`int`, optional): Номер партии.
            landing_type (:obj:`str`, optional): Тип лендинга.
            supported_blocks (:obj:`str`, optional): Поддерживаемые блоки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.InfiniteFeed` | :obj:`None`: Партия ленты или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/infinite-feed'

        params: Dict[str, Any] = {'batchNumber': batch_number, 'supportedBlocks': supported_blocks}
        if landing_type is not None:
            params['landingType'] = landing_type

        result = await self._request.get(url, params, *args, **kwargs)

        return InfiniteFeed.de_json(result, self)

    @log
    async def top_by_genre(
        self,
        category: str,
        genre: str,
        period: str = 'week',
        page: int = 0,
        page_size: int = 20,
        popular_tracks_per_artist: Optional[int] = None,
        chart_region: Optional[str] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[TopByGenre]:
        """Получение популярного в жанре.

        Note:
            Известные значения `category`: `albums`, `artists`, `tracks`.

            Известные значения `period`: `week`, `month`.

        Args:
            category (:obj:`str`): Категория.
            genre (:obj:`str`): Уникальный идентификатор жанра.
            period (:obj:`str`, optional): Период.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            popular_tracks_per_artist (:obj:`int`, optional): Количество популярных треков на исполнителя.
            chart_region (:obj:`str`, optional): Регион чарта, например `russia`.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TopByGenre` | :obj:`None`: Популярное в жанре или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/top/{category}'

        params: Dict[str, Any] = {'genre': genre, 'period': period, 'page': page, 'pageSize': page_size}
        if popular_tracks_per_artist is not None:
            params['popularTracksPerArtist'] = popular_tracks_per_artist
        if chart_region is not None:
            params['chartRegion'] = chart_region

        result = await self._request.get(url, params, *args, **kwargs)

        return TopByGenre.de_json(result, self)

    @log
    async def feed_promotion(
        self,
        promo_id: str,
        check_content: Optional[bool] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[FeedPromotion]:
        """Получение промо из ленты.

        Args:
            promo_id (:obj:`str`): Уникальный идентификатор промо.
            check_content (:obj:`bool`, optional): Проверять ли доступность содержимого.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FeedPromotion` | :obj:`None`: Промо или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/feed/promotions/{promo_id}'

        params: Dict[str, Any] = {}
        if check_content is not None:
            params['checkContent'] = str(check_content).lower()

        result = await self._request.get(url, params, *args, **kwargs)

        return FeedPromotion.de_json(result, self)

    @log
    async def feed_wizard_genres(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[FeedWizardGenres]:
        """Получение жанров для выбора любимых исполнителей.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FeedWizardGenres` | :obj:`None`: Жанры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/feed/wizard2-new/get-genres'

        result = await self._request.get(url, *args, **kwargs)

        return FeedWizardGenres.de_json(result, self)

    @log
    async def feed_wizard_artists(
        self,
        genre: str,
        count_of_new_artists: int,
        showed_artists: Optional[List[Union[str, int]]] = None,
        liked_artists: Optional[List[Union[str, int]]] = None,
        unliked_artists: Optional[List[Union[str, int]]] = None,
        **kwargs: Any,
    ) -> Optional[FeedWizardArtists]:
        """Получение исполнителей жанра для выбора любимых.

        Note:
            Запрос может сохранить переданные отметки.

            Структура ответа может отличаться от описанной.

        Args:
            genre (:obj:`str`): Уникальный идентификатор жанра.
            count_of_new_artists (:obj:`int`): Количество новых исполнителей.
            showed_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Уникальные идентификаторы уже показанных
                исполнителей.
            liked_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Уникальные идентификаторы понравившихся
                исполнителей.
            unliked_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Уникальные идентификаторы исполнителей
                со снятой отметкой.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FeedWizardArtists` | :obj:`None`: Исполнители или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/feed/wizard2-new/get-artists-by-genre'

        body: Dict[str, Any] = {
            'genre': genre,
            'countOfNewArtists': count_of_new_artists,
            'showedArtists': showed_artists if showed_artists is not None else [],
            'likedArtists': liked_artists if liked_artists is not None else [],
            'unlikedArtists': unliked_artists if unliked_artists is not None else [],
        }

        result = await self._request.post(url, json=body, **kwargs)

        return FeedWizardArtists.de_json(result, self)

    @log
    async def feed_wizard_finish(
        self,
        genre: str,
        liked_artists: List[Union[str, int]],
        unliked_artists: Optional[List[Union[str, int]]] = None,
        **kwargs: Any,
    ) -> bool:
        """Завершение выбора любимых исполнителей.

        Note:
            Структура ответа может отличаться от описанной.

        Args:
            genre (:obj:`str`): Уникальный идентификатор жанра.
            liked_artists (:obj:`list` из :obj:`str` | :obj:`int`): Уникальные идентификаторы понравившихся
                исполнителей.
            unliked_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Уникальные идентификаторы исполнителей
                со снятой отметкой.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/feed/wizard2-new/finish'

        body: Dict[str, Any] = {
            'genre': genre,
            'likedArtists': liked_artists,
            'unlikedArtists': unliked_artists if unliked_artists is not None else [],
        }

        _ = await self._request.post(url, json=body, **kwargs)

        return True

    @log
    async def personal_top_artists(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[PersonalTopArtists]:
        """Получение личного топа исполнителей за месяц.

        Note:
            Структура элементов может отличаться от описанной.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PersonalTopArtists` | :obj:`None`: Топ исполнителей или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/personal/top/artists/month'

        result = await self._request.get(url, *args, **kwargs)

        return PersonalTopArtists.de_json(result, self)

    @log
    async def landing_tag_block_entities(
        self,
        metatag_id: str,
        block_type: str,
        page: int = 0,
        page_size: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[LandingItems]:
        """Получение содержимого блока метатега.

        Note:
            Известные значения для аргумента `block_type`: `meta_tag_new_albums`, `meta_tag_popular_playlists`,
            `meta_tag_popular_artists`, `micro_genre_albums`, `micro_genre_top_artists`. На неизвестном типе сервер
            разрывает соединение.

            `page` и `page_size` могут не влиять на ответ.

        Args:
            metatag_id (:obj:`str`): Тег (например, `rock`) или уникальный идентификатор метатега. Для типов
                `micro_genre_*` нужен микрожанр.
            block_type (:obj:`str`): Тип блока.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество элементов на странице.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LandingItems` | :obj:`None`: Содержимое блока или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing-blocks/entities/tag/{metatag_id}/block/{block_type}'

        params: Dict[str, Any] = {'page': page, 'page-size': page_size}

        result = await self._request.get(url, params, *args, **kwargs)

        return LandingItems.de_json(result, self)

    @log
    async def landing_promo_preview(
        self,
        promo_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[PromotionPreview]:
        """Получение предпросмотра промо.

        Args:
            promo_id (:obj:`str`): Уникальный идентификатор промо.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PromotionPreview` | :obj:`None`: Предпросмотр промо или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/landing/promo/preview'

        params: Dict[str, Any] = {'promoId': promo_id}

        result = await self._request.get(url, params, *args, **kwargs)

        return PromotionPreview.de_json(result, self)

    @log
    async def feed_wizard_entry_block(
        self,
        artist_ids: List[Union[str, int]],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[FeedWizardEntryBlock]:
        """Получение приглашения выбрать любимых исполнителей.

        Args:
            artist_ids (:obj:`list` из :obj:`str` | :obj:`int`): Уникальные идентификаторы исполнителей.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FeedWizardEntryBlock` | :obj:`None`: Приглашение или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/feed/wizard/entry-block'

        params: Dict[str, Any] = {'artist-ids': ','.join(str(artist_id) for artist_id in artist_ids)}

        result = await self._request.get(url, params, *args, **kwargs)

        return FeedWizardEntryBlock.de_json(result, self)

    @log
    async def feed_playlist_seen(
        self,
        playlist_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> bool:
        """Отметка плейлиста из ленты просмотренным.

        Note:
            Запрос меняет состояние аккаунта, хотя отправляется методом GET.

            Структура ответа может отличаться от описанной.

        Args:
            playlist_id (:obj:`str`): Уникальный идентификатор плейлиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/feed/playlists/seen'

        params: Dict[str, Any] = {'playlistId': playlist_id}

        _ = await self._request.get(url, params, *args, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`feed_wizard_is_passed`
    feedWizardIsPassed = feed_wizard_is_passed
    #: Псевдоним для :attr:`new_releases`
    newReleases = new_releases
    #: Псевдоним для :attr:`new_playlists`
    newPlaylists = new_playlists
    #: Псевдоним для :attr:`landing_block_entities`
    landingBlockEntities = landing_block_entities
    #: Псевдоним для :attr:`landing_skeleton`
    landingSkeleton = landing_skeleton
    #: Псевдоним для :attr:`skeleton_block`
    skeletonBlock = skeleton_block
    #: Псевдоним для :attr:`landing_special_header`
    landingSpecialHeader = landing_special_header
    #: Псевдоним для :attr:`infinite_feed`
    infiniteFeed = infinite_feed
    #: Псевдоним для :attr:`top_by_genre`
    topByGenre = top_by_genre
    #: Псевдоним для :attr:`feed_promotion`
    feedPromotion = feed_promotion
    #: Псевдоним для :attr:`feed_wizard_genres`
    feedWizardGenres = feed_wizard_genres
    #: Псевдоним для :attr:`feed_wizard_artists`
    feedWizardArtists = feed_wizard_artists
    #: Псевдоним для :attr:`feed_wizard_finish`
    feedWizardFinish = feed_wizard_finish
    #: Псевдоним для :attr:`personal_top_artists`
    personalTopArtists = personal_top_artists
    #: Псевдоним для :attr:`landing_tag_block_entities`
    landingTagBlockEntities = landing_tag_block_entities
    #: Псевдоним для :attr:`landing_promo_preview`
    landingPromoPreview = landing_promo_preview
    #: Псевдоним для :attr:`feed_wizard_entry_block`
    feedWizardEntryBlock = feed_wizard_entry_block
    #: Псевдоним для :attr:`feed_playlist_seen`
    feedPlaylistSeen = feed_playlist_seen
