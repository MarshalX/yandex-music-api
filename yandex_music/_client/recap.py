##############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/recap.py. DON'T EDIT IT BY HANDS #
##############################################################################################

from typing import TYPE_CHECKING, Any, Optional, Union

from yandex_music import RecapSlides
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class RecapMixin(ClientBase):
    """Итоги прослушивания.

    Миксин для методов, связанных с итогами прослушивания.
    """

    _request: 'Request'

    @log
    def recap_user(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[RecapSlides]:
        """Получение итогов пользователя.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RecapSlides` | :obj:`None`: Слайды или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/recap-slides/user'

        result = self._request.get(url, *args, **kwargs)

        return RecapSlides.de_json(result, self)

    @log
    def recap_kids(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[RecapSlides]:
        """Получение детских итогов.

        Note:
            Если итогов нет, список слайдов пуст.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RecapSlides` | :obj:`None`: Слайды или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/recap-slides/kids'

        result = self._request.get(url, *args, **kwargs)

        return RecapSlides.de_json(result, self)

    @log
    def recap_artist(
        self,
        artist_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[RecapSlides]:
        """Получение итогов исполнителя.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор исполнителя.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RecapSlides` | :obj:`None`: Слайды или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/recap-slides/artist/{artist_id}'

        result = self._request.get(url, *args, **kwargs)

        return RecapSlides.de_json(result, self)

    @log
    def recap_podcast(
        self,
        podcast_id: Union[str, int],
        *args: Any,
        **kwargs: Any,
    ) -> Optional[RecapSlides]:
        """Получение итогов подкаста.

        Args:
            podcast_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома подкаста.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RecapSlides` | :obj:`None`: Слайды или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/recap-slides/podcast/{podcast_id}'

        result = self._request.get(url, *args, **kwargs)

        return RecapSlides.de_json(result, self)

    @log
    def recap_special(
        self,
        campaign_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[RecapSlides]:
        """Получение итогов особой кампании.

        Note:
            Если итогов нет, список слайдов пуст.

        Args:
            campaign_id (:obj:`str`): Уникальный идентификатор кампании.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RecapSlides` | :obj:`None`: Слайды или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/recap-slides/special/{campaign_id}'

        result = self._request.get(url, *args, **kwargs)

        return RecapSlides.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`recap_user`
    recapUser = recap_user
    #: Псевдоним для :attr:`recap_kids`
    recapKids = recap_kids
    #: Псевдоним для :attr:`recap_artist`
    recapArtist = recap_artist
    #: Псевдоним для :attr:`recap_podcast`
    recapPodcast = recap_podcast
    #: Псевдоним для :attr:`recap_special`
    recapSpecial = recap_special
