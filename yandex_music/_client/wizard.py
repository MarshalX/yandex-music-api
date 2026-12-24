###############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/wizard.py. DON'T EDIT IT BY HANDS #
###############################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import WizardInitialArtists, WizardLikes, WizardSelectedArtist, WizardSimilarArtists, WizardStatus
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class WizardMixin(ClientBase):
    """Выбор любимых исполнителей.

    Миксин для методов, связанных с выбором любимых исполнителей, по которому настраиваются рекомендации.
    """

    _request: 'Request'

    @log
    def wizard_status(self, entry_point: Optional[str] = None, *args: Any, **kwargs: Any) -> Optional[WizardStatus]:
        """Проверка, нужно ли пройти выбор любимых исполнителей.

        Note:
            Известные значения `entry_point`: `RELOGIN`.

        Args:
            entry_point (:obj:`str`, optional): Откуда открывается выбор.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WizardStatus` | :obj:`None`: Необходимость выбора или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/is-need-to-pass'

        params: Dict[str, str] = {}
        if entry_point is not None:
            params['entryPoint'] = entry_point

        result = self._request.get(url, params, *args, **kwargs)

        return WizardStatus.de_json(result, self)

    @log
    def wizard_initial_artists(
        self,
        genre: str = 'all',
        matrix_width: int = 9,
        matrix_height: int = 9,
        wizard_type: str = 'VERTICAL',
        **kwargs: Any,
    ) -> Optional[WizardInitialArtists]:
        """Получение начального набора исполнителей для выбора.

        Note:
            Известные значения `wizard_type`: `VERTICAL`, `BOTH_DIMENSIONS`.

        Args:
            genre (:obj:`str`, optional): Уникальный идентификатор жанра. По умолчанию все жанры.
            matrix_width (:obj:`int`, optional): Ширина сетки.
            matrix_height (:obj:`int`, optional): Высота сетки.
            wizard_type (:obj:`str`, optional): Направление роста сетки.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WizardInitialArtists` | :obj:`None`: Исполнители и жанры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/initial-artists'

        body = {
            'genre': genre,
            'matrixWidth': matrix_width,
            'matrixHeight': matrix_height,
            'wizardType': wizard_type,
        }

        result = self._request.post(url, json=body, **kwargs)

        return WizardInitialArtists.de_json(result, self)

    @log
    def wizard_similar_artists(
        self,
        current_artists: List[WizardSelectedArtist],
        genre: str = 'all',
        wizard_type: str = 'VERTICAL',
        **kwargs: Any,
    ) -> Optional[WizardSimilarArtists]:
        """Получение исполнителей, похожих на показанных в сетке.

        Note:
            Известные значения `wizard_type`: `VERTICAL`, `BOTH_DIMENSIONS`.

        Args:
            current_artists (:obj:`list` из :obj:`yandex_music.WizardSelectedArtist`): Исполнители,
                которые уже есть в сетке.
            genre (:obj:`str`, optional): Уникальный идентификатор жанра. По умолчанию все жанры.
            wizard_type (:obj:`str`, optional): Направление роста сетки.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WizardSimilarArtists` | :obj:`None`: Похожие исполнители или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/similar-artists'

        body = {
            'genre': genre,
            'currentArtists': [artist.to_dict(for_request=True) for artist in current_artists],
            'wizardType': wizard_type,
        }

        result = self._request.post(url, json=body, **kwargs)

        return WizardSimilarArtists.de_json(result, self)

    @log
    def wizard_similar_artists_by_tap(
        self,
        selected_artist: WizardSelectedArtist,
        current_artists: List[WizardSelectedArtist],
        genre: str = 'all',
        wizard_type: str = 'VERTICAL',
        **kwargs: Any,
    ) -> Optional[WizardSimilarArtists]:
        """Получение исполнителей, похожих на выбранного в сетке.

        Note:
            Известные значения `wizard_type`: `VERTICAL`, `BOTH_DIMENSIONS`.

            Метод отмечает выбранного исполнителя как понравившегося.

        Args:
            selected_artist (:obj:`yandex_music.WizardSelectedArtist`): Выбранный исполнитель.
            current_artists (:obj:`list` из :obj:`yandex_music.WizardSelectedArtist`): Исполнители,
                которые уже есть в сетке.
            genre (:obj:`str`, optional): Уникальный идентификатор жанра. По умолчанию все жанры.
            wizard_type (:obj:`str`, optional): Направление роста сетки.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WizardSimilarArtists` | :obj:`None`: Похожие исполнители и прогресс или
                :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/similar-artists-by-tap'

        body = {
            'genre': genre,
            'selectedArtist': selected_artist.to_dict(for_request=True),
            'currentArtists': [artist.to_dict(for_request=True) for artist in current_artists],
            'wizardType': wizard_type,
        }

        result = self._request.post(url, json=body, **kwargs)

        return WizardSimilarArtists.de_json(result, self)

    @log
    def wizard_like(self, artist_id: Union[str, int], **kwargs: Any) -> Optional[WizardLikes]:
        """Выбор исполнителя.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор исполнителя.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WizardLikes` | :obj:`None`: Выбранные исполнители и прогресс или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/like'

        body = {'selectedArtist': str(artist_id)}

        result = self._request.post(url, json=body, **kwargs)

        return WizardLikes.de_json(result, self)

    @log
    def wizard_unlike(self, artist_id: Union[str, int], **kwargs: Any) -> Optional[WizardLikes]:
        """Отмена выбора исполнителя.

        Args:
            artist_id (:obj:`str` | :obj:`int`): Уникальный идентификатор исполнителя.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WizardLikes` | :obj:`None`: Выбранные исполнители и прогресс или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/unlike'

        body = {'selectedArtist': str(artist_id)}

        result = self._request.post(url, json=body, **kwargs)

        return WizardLikes.de_json(result, self)

    @log
    def wizard_close(self, **kwargs: Any) -> bool:
        """Закрытие выбора исполнителей без завершения.

        Args:
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/close'

        _ = self._request.put(url, **kwargs)

        return True

    @log
    def wizard_finish(self, *args: Any, **kwargs: Any) -> bool:
        """Завершение выбора исполнителей.

        Note:
            Запрос изменяет аккаунт, хотя отправляется методом GET.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wizard3/finish'

        _ = self._request.get(url, *args, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`wizard_status`
    wizardStatus = wizard_status
    #: Псевдоним для :attr:`wizard_initial_artists`
    wizardInitialArtists = wizard_initial_artists
    #: Псевдоним для :attr:`wizard_similar_artists`
    wizardSimilarArtists = wizard_similar_artists
    #: Псевдоним для :attr:`wizard_similar_artists_by_tap`
    wizardSimilarArtistsByTap = wizard_similar_artists_by_tap
    #: Псевдоним для :attr:`wizard_like`
    wizardLike = wizard_like
    #: Псевдоним для :attr:`wizard_unlike`
    wizardUnlike = wizard_unlike
    #: Псевдоним для :attr:`wizard_close`
    wizardClose = wizard_close
    #: Псевдоним для :attr:`wizard_finish`
    wizardFinish = wizard_finish
