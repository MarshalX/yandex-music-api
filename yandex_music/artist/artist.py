from dataclasses import field
from typing import TYPE_CHECKING, Any, List, Optional, Union

from typing_extensions import override

from yandex_music import YandexMusicModel
from yandex_music.exceptions import IdMissingError
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import (
        AlbumActionButton,
        ArtistAlbums,
        ArtistDeprecation,
        ArtistDonationInfo,
        ArtistExtraAction,
        ArtistTracks,
        ArtistTrailerStatus,
        ClientType,
        ContentRestrictions,
        Counts,
        Cover,
        CoverDerivedColors,
        Description,
        JSONType,
        Link,
        Ratings,
        Track,
    )


@model
class Artist(YandexMusicModel):
    """Класс, представляющий исполнителя.

    Attributes:
        id (:obj:`int`, optional): Уникальный идентификатор.
        error (:obj:`str`, optional): Сообщение об ошибке с объяснением почему не вернуло исполнителя.
        reason (:obj:`str`, optional): Причина отсутствия исполнителя (сообщение об ошибке).
        name (:obj:`str`, optional): Название.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        various (:obj:`bool`, optional): TODO.
        composer (:obj:`bool`, optional): TODO.
        genres (:obj:`list` из :obj:`str`, optional): Жанры.
        og_image (:obj:`str`, optional): Ссылка на изображение для Open Graph.
        op_image (:obj:`str`, optional): Ссылка на изображение обложки. Используется когда не указано поле cover.
        no_pictures_from_search: TODO.
        counts (:obj:`yandex_music.Counts`, optional): Счётчики.
        available (:obj:`bool`, optional): Доступен ли для прослушивания.
        ratings (:obj:`yandex_music.Ratings`, optional): Рейтинги.
        links (:obj:`list` из :obj:`yandex_music.Link`, optional): Ссылки на ресурсы исполнителя.
        tickets_available (:obj:`bool`, optional): Имеются ли в продаже билеты на концерт.
        likes_count (:obj:`int`, optional): Количество лайков.
        popular_tracks (:obj:`list` из :obj:`yandex_music.Track`, optional): Популярные треки.
        regions (:obj:`list` из :obj:`str`, optional): Регион TODO.
        decomposed (:obj:`list` из :obj:`str` и :obj:`yandex_music.Artist`, optional): Декомпозиция всех исполнителей.
            Лист, где чередуется разделитель и артист. Фиты и прочее.
        full_names: TODO.
        hand_made_description (:obj:`str`, optional): Описание от Яндекс TODO.
        description (:obj:`yandex_music.Description`, optional): Описание.
        countries (:obj:`list` из :obj:`str`, optional): Страны.
        en_wikipedia_link (:obj:`str`, optional): Адрес страницы на wikipedia.org.
        db_aliases (:obj:`list` из :obj:`str`, optional): Другие названия. Как правило названия на разных языках.
        aliases: TODO.
        init_date (:obj:`str`, optional): Дата начала в формате YYYY-MM-DD или YYYY.
        end_date (:obj:`str`, optional): Дата окончания в формате YYYY-MM-DD или YYYY.
        ya_money_id (:obj:`str`): Номер кошеляка Яндекс.Деньги TODO.
        disclaimers (:obj:`list` из :obj:`str`, optional): Дисклеймеры, например ["foreignAgent"].
        content_restrictions (:obj:`yandex_music.ContentRestrictions`, optional): Ограничения контента.
        cutout_cover (:obj:`yandex_music.Cover`, optional): Вырезанная обложка артиста.
        derived_colors (:obj:`yandex_music.CoverDerivedColors`, optional): Производные цвета обложки артиста.
        action_button (:obj:`yandex_music.AlbumActionButton`, optional): Кнопка-действие для перехода по ссылке.
        donation_info (:obj:`yandex_music.ArtistDonationInfo`, optional): Ссылка на донат артисту.
        has_trailer (:obj:`bool`, optional): Есть ли у артиста трейлер.
        trailer (:obj:`yandex_music.ArtistTrailerStatus`, optional): Доступность трейлера артиста.
        deprecation (:obj:`yandex_music.ArtistDeprecation`, optional): Сведения об устаревшей карточке артиста.
        extra_actions (:obj:`list` из :obj:`yandex_music.ArtistExtraAction`): Дополнительные кнопки-действия (донат,
            билеты на концерт и т.п.).
        client (:obj:`yandex_music.Client`): Клиент Yandex Music.
    """

    id: Optional[int] = None
    error: Optional[str] = None
    reason: Optional[str] = None
    name: Optional[str] = None
    cover: Optional['Cover'] = None
    various: Optional[bool] = None
    composer: Optional[bool] = None
    genres: Optional[List[str]] = None
    og_image: Optional[str] = None
    op_image: Optional[str] = None
    no_pictures_from_search: Any = None
    counts: Optional['Counts'] = None
    available: Optional[bool] = None
    ratings: Optional['Ratings'] = None
    links: Optional[List['Link']] = None
    tickets_available: Optional[bool] = None
    likes_count: Optional[int] = None
    popular_tracks: Optional[List['Track']] = None
    regions: Optional[List[str]] = None
    decomposed: Optional[List[Union[str, 'Artist']]] = None
    full_names: Any = None
    hand_made_description: Optional[str] = None
    description: Optional['Description'] = None
    countries: Optional[List[str]] = None
    en_wikipedia_link: Optional[str] = None
    db_aliases: Optional[List[str]] = None
    aliases: Any = None
    init_date: Optional[str] = None
    end_date: Optional[str] = None
    ya_money_id: Optional[str] = None
    disclaimers: Optional[List[str]] = None
    content_restrictions: Optional['ContentRestrictions'] = None
    cutout_cover: Optional['Cover'] = None
    derived_colors: Optional['CoverDerivedColors'] = None
    action_button: Optional['AlbumActionButton'] = None
    donation_info: Optional['ArtistDonationInfo'] = None
    has_trailer: Optional[bool] = None
    trailer: Optional['ArtistTrailerStatus'] = None
    deprecation: Optional['ArtistDeprecation'] = None
    extra_actions: List['ArtistExtraAction'] = field(default_factory=list)
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.name, self.cover)

    @property
    def id_required(self) -> int:
        """Возвращает ID исполнителя, удостоверяясь, что он указан.

        Raises:
            IdMissingError: Если ID исполнителя не установлен.

        Returns:
            :obj:`int`: Уникальный идентификатор исполнителя.
        """
        if self.id is None:
            raise IdMissingError('Artist.id is required')

        return self.id

    def get_op_image_url(self, size: str = '200x200') -> str:
        """Возвращает URL OP обложки.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`str`: URL обложки.
        """
        assert isinstance(self.op_image, str)
        return f'https://{self.op_image.replace("%%", size)}'

    def get_og_image_url(self, size: str = '200x200') -> str:
        """Возвращает URL OG обложки.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`str`: URL обложки.
        """
        assert isinstance(self.og_image, str)
        return f'https://{self.og_image.replace("%%", size)}'

    def download_og_image(self, filename: str, size: str = '200x200') -> None:
        """Загрузка изображения для Open Graph.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_client(self.client)
        self.client.request.download(self.get_og_image_url(size), filename)

    async def download_og_image_async(self, filename: str, size: str = '200x200') -> None:
        """Загрузка изображения для Open Graph.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_async_client(self.client)
        await self.client.request.download(self.get_og_image_url(size), filename)

    def download_op_image(self, filename: str, size: str = '200x200') -> None:
        """Загрузка обложки.

        Notes:
            Используйте это только когда нет self.cover!

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_client(self.client)
        self.client.request.download(self.get_op_image_url(size), filename)

    async def download_op_image_async(self, filename: str, size: str = '200x200') -> None:
        """Загрузка обложки.

        Notes:
            Используйте это только когда нет self.cover!

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_async_client(self.client)
        await self.client.request.download(self.get_op_image_url(size), filename)

    def download_og_image_bytes(self, size: str = '200x200') -> bytes:
        """Загрузка изображения для Open Graph и возврат в виде байтов.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Изображение в виде байтов.
        """
        assert self.valid_client(self.client)
        return self.client.request.retrieve(self.get_og_image_url(size))

    async def download_og_image_bytes_async(self, size: str = '200x200') -> bytes:
        """Загрузка изображения для Open Graph и возврат в виде байтов.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Изображение в виде байтов.
        """
        assert self.valid_async_client(self.client)
        return await self.client.request.retrieve(self.get_og_image_url(size))

    def download_op_image_bytes(self, size: str = '200x200') -> bytes:
        """Загрузка обложки и возврат в виде байтов.

        Notes:
            Используйте это только когда нет self.cover!

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Обложка в виде байтов.
        """
        assert self.valid_client(self.client)
        return self.client.request.retrieve(self.get_op_image_url(size))

    async def download_op_image_bytes_async(self, size: str = '200x200') -> bytes:
        """Загрузка обложки и возврат в виде байтов.

        Notes:
            Используйте это только когда нет self.cover!

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Обложка в виде байтов.
        """
        assert self.valid_async_client(self.client)
        return await self.client.request.retrieve(self.get_op_image_url(size))

    def like(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            client.users_likes_artists_add(artist.id_required, user.id *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.users_likes_artists_add(self.id_required, self.client.account_uid, *args, **kwargs)

    async def like_async(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            await client.users_likes_artists_add(artist.id_required, user.id *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.users_likes_artists_add(self.id_required, self.client.account_uid, *args, **kwargs)

    def dislike(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            client.users_likes_artists_remove(artist.id_required, user.id *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.users_likes_artists_remove(self.id_required, self.client.account_uid, *args, **kwargs)

    async def dislike_async(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            await client.users_likes_artists_remove(artist.id_required, user.id *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.users_likes_artists_remove(self.id_required, self.client.account_uid, *args, **kwargs)

    def get_tracks(self, page: int = 0, page_size: int = 20, *args: Any, **kwargs: Any) -> Optional['ArtistTracks']:
        """Сокращение.

        Сокращение для::

            client.artists_tracks(artist.id_required, page, page_size, *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.artists_tracks(self.id_required, page, page_size, *args, **kwargs)

    async def get_tracks_async(
        self, page: int = 0, page_size: int = 20, *args: Any, **kwargs: Any
    ) -> Optional['ArtistTracks']:
        """Сокращение.

        Сокращение для::

            await client.artists_tracks(artist.id_required, page, page_size, *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.artists_tracks(self.id_required, page, page_size, *args, **kwargs)

    def get_albums(
        self, page: int = 0, page_size: int = 20, sort_by: str = 'year', *args: Any, **kwargs: Any
    ) -> Optional['ArtistAlbums']:
        """Сокращение.

        Сокращение для::

            client.artists_direct_albums(artist.id_required, page, page_size, sort_by, *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.artists_direct_albums(self.id_required, page, page_size, sort_by, *args, **kwargs)

    async def get_albums_async(
        self, page: int = 0, page_size: int = 20, sort_by: str = 'year', *args: Any, **kwargs: Any
    ) -> Optional['ArtistAlbums']:
        """Сокращение.

        Сокращение для::

            await client.artists_direct_albums(artist.id_required, page, page_size, sort_by, *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.artists_direct_albums(self.id_required, page, page_size, sort_by, *args, **kwargs)

    @classmethod
    @override
    def de_json(cls, data: 'JSONType', client: 'ClientType') -> Optional['Artist']:
        """Десериализация объекта.

        Args:
            data (:obj:`dict`): Поля и значения десериализуемого объекта.
            client (:obj:`yandex_music.Client`): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.Artist`: Исполнитель.
        """
        if not cls.is_dict_model_data(data):
            return None

        cls_data = cls.de_nested(cls.cleanup_data(data, client), client)

        # Мне всё равно как в яндухе на клиентах солвят свой бэковский костыль
        decomposed = cls_data.get('decomposed')
        if isinstance(decomposed, list):
            decomposed_items: List[Union[str, Artist]] = []
            for part in decomposed:
                if isinstance(part, str):
                    decomposed_items.append(part)
                elif isinstance(part, dict):
                    artist = Artist.de_json(part, client)
                    if artist is not None:
                        decomposed_items.append(artist)

            cls_data['decomposed'] = decomposed_items

        return cls.construct(cls_data, client)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`id_required`
    idRequired = id_required
    #: Псевдоним для :attr:`get_op_image_url`
    getOpImageUrl = get_op_image_url
    #: Псевдоним для :attr:`get_og_image_url`
    getOgImageUrl = get_og_image_url
    #: Псевдоним для :attr:`download_og_image`
    downloadOgImage = download_og_image
    #: Псевдоним для :attr:`download_og_image_async`
    downloadOgImageAsync = download_og_image_async
    #: Псевдоним для :attr:`download_op_image`
    downloadOpImage = download_op_image
    #: Псевдоним для :attr:`download_op_image_async`
    downloadOpImageAsync = download_op_image_async
    #: Псевдоним для :attr:`download_og_image_bytes`
    downloadOgImageBytes = download_og_image_bytes
    #: Псевдоним для :attr:`download_og_image_bytes_async`
    downloadOgImageBytesAsync = download_og_image_bytes_async
    #: Псевдоним для :attr:`download_op_image_bytes`
    downloadOpImageBytes = download_op_image_bytes
    #: Псевдоним для :attr:`download_op_image_bytes_async`
    downloadOpImageBytesAsync = download_op_image_bytes_async
    #: Псевдоним для :attr:`like_async`
    likeAsync = like_async
    #: Псевдоним для :attr:`dislike_async`
    dislikeAsync = dislike_async
    #: Псевдоним для :attr:`get_tracks`
    getTracks = get_tracks
    #: Псевдоним для :attr:`get_tracks_async`
    getTracksAsync = get_tracks_async
    #: Псевдоним для :attr:`get_albums`
    getAlbums = get_albums
    #: Псевдоним для :attr:`get_albums_async`
    getAlbumsAsync = get_albums_async
