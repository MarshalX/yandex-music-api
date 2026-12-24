#############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/wave.py. DON'T EDIT IT BY HANDS #
#############################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import (
    CollectionWaves,
    Wave,
    WaveAnimations,
    WaveBatch,
    WaveButton,
    WaveSettings,
    WaveShare,
    WaveShareLink,
)
from yandex_music._client import log
from yandex_music._client_base import ClientBase, is_dict

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class WaveMixin(ClientBase):
    """Волна.

    Миксин для методов, связанных с волной (последняя волна пользователя, её настройки, волны из коллекции и
    ссылки на волны).
    """

    _request: 'Request'

    @log
    def rotor_wave_last(self, *args: Any, **kwargs: Any) -> Optional[Wave]:
        """Получение последней запущенной волны пользователя.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Wave` | :obj:`None`: Последняя волна или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/rotor/wave/last'

        result = self._request.get(url, *args, **kwargs)

        return Wave.de_json(result, self)

    @log
    def rotor_wave_last_reset(self, **kwargs: Any) -> bool:
        """Сброс последней запущенной волны пользователя на «Мою волну».

        Args:
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True` при успешном выполнении запроса, иначе :obj:`False`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/rotor/wave/last/reset'

        result = self._request.post(url, **kwargs)

        return is_dict(result) and result.get('result') == 'ok'

    @log
    def rotor_wave_settings(
        self, seeds: Optional[Union[str, List[str]]] = None, *args: Any, **kwargs: Any
    ) -> Optional[WaveSettings]:
        """Получение настроек волны: контекстов (занятий) и доступных значений настроек.

        Args:
            seeds (:obj:`str` | :obj:`list` из :obj:`str`, optional): Сиды волны (например, `user:onyourwave`).
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveSettings` | :obj:`None`: Настройки волны или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/rotor/wave/settings'

        params: Dict[str, str] = {}
        if seeds is not None and len(seeds) > 0:
            params['seeds'] = seeds if isinstance(seeds, str) else ','.join(seeds)

        result = self._request.get(url, params, *args, **kwargs)

        return WaveSettings.de_json(result, self)

    @log
    def collection_waves(
        self,
        filter_: Optional[str] = None,
        size: Optional[int] = None,
        page_token: Optional[str] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[CollectionWaves]:
        """Получение волн из коллекции: понравившихся и комнат.

        Note:
            Известные значения `filter_`: `all`, `liked`, `rooms`.

        Args:
            filter_ (:obj:`str`, optional): Какие волны вернуть. По умолчанию все.
            size (:obj:`int`, optional): Количество элементов на странице.
            page_token (:obj:`str`, optional): Токен страницы из
                :attr:`yandex_music.CollectionWaves.next_page_token`.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.CollectionWaves` | :obj:`None`: Страница волн или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/collection/v1/waves'

        params = {'filter': filter_, 'size': size, 'pageToken': page_token}
        params = {key: value for key, value in params.items() if value is not None}

        result = self._request.get(url, params, *args, **kwargs)

        return CollectionWaves.de_json(result, self)

    @staticmethod
    def _wave_likes(waves: List[List[str]], timestamp: Optional[str]) -> List[Dict[str, Union[str, List[str]]]]:
        if timestamp is None:
            return [{'seeds': seeds} for seeds in waves]

        return [{'seeds': seeds, 'timestamp': timestamp} for seeds in waves]

    @log
    def collection_waves_like(self, waves: List[List[str]], timestamp: Optional[str] = None, **kwargs: Any) -> bool:
        """Добавление волн в понравившиеся.

        Note:
            Пример `waves`: `[['artist:12345'], ['genre:rock', 'settingDiversity:discover']]`.

        Args:
            waves (:obj:`list` из :obj:`list` из :obj:`str`): Волны, каждая задаётся списком сидов.
            timestamp (:obj:`str`, optional): Время действия в формате ISO 8601, общее для всех волн. Например,
                `2020-01-02T03:04:05.678Z`.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/collection/v1/waves/like'

        body = {'waves': self._wave_likes(waves, timestamp)}

        _ = self._request.post(url, json=body, **kwargs)

        return True

    @log
    def collection_waves_unlike(self, waves: List[List[str]], timestamp: Optional[str] = None, **kwargs: Any) -> bool:
        """Удаление волн из понравившихся.

        Args:
            waves (:obj:`list` из :obj:`list` из :obj:`str`): Волны, каждая задаётся списком сидов.
            timestamp (:obj:`str`, optional): Время действия в формате ISO 8601, общее для всех волн. Например,
                `2020-01-02T03:04:05.678Z`.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/collection/v1/waves/unlike'

        body = {'waves': self._wave_likes(waves, timestamp)}

        _ = self._request.post(url, json=body, **kwargs)

        return True

    @log
    def waves_batch(self, waves: List[List[str]], **kwargs: Any) -> Optional[WaveBatch]:
        """Получение нескольких волн по сидам.

        Note:
            Волны с неизвестными сидами возвращаются в :attr:`yandex_music.WaveBatch.errors`.

        Args:
            waves (:obj:`list` из :obj:`list` из :obj:`str`): Волны, каждая задаётся списком сидов.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveBatch` | :obj:`None`: Найденные волны и ошибки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/v1/waves/get-batch'

        body = {'waves': [{'waveId': {'seeds': seeds}} for seeds in waves]}

        result = self._request.put(url, json=body, **kwargs)

        return WaveBatch.de_json(result, self)

    @log
    def wave_share_create(self, seeds: Union[str, List[str]], **kwargs: Any) -> Optional[WaveShareLink]:
        """Создание ссылки, по которой можно поделиться волной.

        Args:
            seeds (:obj:`str` | :obj:`list` из :obj:`str`): Сиды волны (например, `artist:12345`).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveShareLink` | :obj:`None`: Идентификатор ссылки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/v1/shares'

        body = {'seeds': [seeds] if isinstance(seeds, str) else seeds}

        result = self._request.put(url, json=body, **kwargs)

        return WaveShareLink.de_json(result, self)

    @log
    def wave_share(self, share_id: str, *args: Any, **kwargs: Any) -> Optional[WaveShare]:
        """Получение волны, которой поделились по ссылке.

        Args:
            share_id (:obj:`str`): Уникальный идентификатор ссылки.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveShare` | :obj:`None`: Волна или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/v1/shares/{share_id}'

        result = self._request.get(url, *args, **kwargs)

        return WaveShare.de_json(result, self)

    @log
    def wave_animations(self, *args: Any, **kwargs: Any) -> Optional[WaveAnimations]:
        """Получение анимаций волны.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveAnimations` | :obj:`None`: Анимации или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/custom-wave/animations'

        result = self._request.get(url, *args, **kwargs)

        return WaveAnimations.de_json(result, self)

    @log
    def wave_button_personal_collection(self, *args: Any, **kwargs: Any) -> Optional[WaveButton]:
        """Получение кнопки запуска волны по коллекции.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveButton` | :obj:`None`: Кнопка волны или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/custom-wave/wave-button/personal-collection'

        result = self._request.get(url, *args, **kwargs)

        return WaveButton.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`rotor_wave_last`
    rotorWaveLast = rotor_wave_last
    #: Псевдоним для :attr:`rotor_wave_last_reset`
    rotorWaveLastReset = rotor_wave_last_reset
    #: Псевдоним для :attr:`rotor_wave_settings`
    rotorWaveSettings = rotor_wave_settings
    #: Псевдоним для :attr:`collection_waves`
    collectionWaves = collection_waves
    #: Псевдоним для :attr:`collection_waves_like`
    collectionWavesLike = collection_waves_like
    #: Псевдоним для :attr:`collection_waves_unlike`
    collectionWavesUnlike = collection_waves_unlike
    #: Псевдоним для :attr:`waves_batch`
    wavesBatch = waves_batch
    #: Псевдоним для :attr:`wave_share_create`
    waveShareCreate = wave_share_create
    #: Псевдоним для :attr:`wave_share`
    waveShare = wave_share
    #: Псевдоним для :attr:`wave_animations`
    waveAnimations = wave_animations
    #: Псевдоним для :attr:`wave_button_personal_collection`
    waveButtonPersonalCollection = wave_button_personal_collection
