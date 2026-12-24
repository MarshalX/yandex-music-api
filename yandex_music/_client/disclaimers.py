####################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/disclaimers.py. DON'T EDIT IT BY HANDS #
####################################################################################################

from typing import TYPE_CHECKING, Any, List, Optional, Union

from yandex_music import Disclaimer, DisclaimerInfo
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class DisclaimersMixin(ClientBase):
    """Дисклеймеры.

    Миксин для методов, связанных с получением дисклеймеров контента.
    """

    _request: 'Request'

    def _get_disclaimer(
        self,
        entity_type: str,
        entity_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Disclaimer]:
        """Получение дисклеймера контента.

        Note:
            Известные типы сущностей: ``tracks``, ``clips``, ``albums``, ``artists``.

        Args:
            entity_type (:obj:`str`): Тип сущности (``tracks``, ``clips``, ``albums``).
            entity_id (:obj:`str` | :obj:`int`): Уникальный идентификатор сущности.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Disclaimer` | :obj:`None`: Дисклеймер контента или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/{entity_type}/{entity_id}/disclaimer'

        result = self._request.get(url, *args, **kwargs)

        return Disclaimer.de_json(result, self)

    @log
    def tracks_disclaimer(self, track_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[Disclaimer]:
        """Получение дисклеймера трека.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Disclaimer` | :obj:`None`: Дисклеймер трека или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return self._get_disclaimer('tracks', track_id, *args, **kwargs)

    @log
    def clips_disclaimer(self, clip_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[Disclaimer]:
        """Получение дисклеймера клипа.

        Args:
            clip_id (:obj:`str` | :obj:`int`): Уникальный идентификатор клипа.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Disclaimer` | :obj:`None`: Дисклеймер клипа или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return self._get_disclaimer('clips', clip_id, *args, **kwargs)

    @log
    def albums_disclaimer(self, album_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[Disclaimer]:
        """Получение дисклеймера альбома.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Disclaimer` | :obj:`None`: Дисклеймер альбома или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return self._get_disclaimer('albums', album_id, *args, **kwargs)

    @log
    def artists_disclaimer(self, artist_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[Disclaimer]:
        """Получение дисклеймера артиста.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор артиста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Disclaimer` | :obj:`None`: Дисклеймер артиста или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return self._get_disclaimer('artists', artist_id, *args, **kwargs)

    @log
    def disclaimers(self, *args: Any, **kwargs: Any) -> List[DisclaimerInfo]:
        """Получение справочника дисклеймеров.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.DisclaimerInfo`: Описания дисклеймеров.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/disclaimers'

        result = self._request.get(url, *args, **kwargs)

        return list(DisclaimerInfo.de_list(result, self))

    # camelCase псевдонимы

    #: Псевдоним для :attr:`tracks_disclaimer`
    tracksDisclaimer = tracks_disclaimer
    #: Псевдоним для :attr:`clips_disclaimer`
    clipsDisclaimer = clips_disclaimer
    #: Псевдоним для :attr:`albums_disclaimer`
    albumsDisclaimer = albums_disclaimer
    #: Псевдоним для :attr:`artists_disclaimer`
    artistsDisclaimer = artists_disclaimer
