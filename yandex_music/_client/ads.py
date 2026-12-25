############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/ads.py. DON'T EDIT IT BY HANDS #
############################################################################################

from typing import TYPE_CHECKING, Any, Dict, Optional, Union

from yandex_music import AfterTrackAd
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class AdsMixin(ClientBase):
    """Реклама между треками.

    Миксин для методов, связанных с рекламой для аккаунтов без подписки.
    """

    _request: 'Request'

    @log
    def ads_after_track(
        self,
        next_track_id: Optional[Union[str, int]] = None,
        prev_track_id: Optional[Union[str, int]] = None,
        from_: str = 'mobile-landing-origin-default',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[AfterTrackAd]:
        """Получение решения о показе рекламы после трека.

        Note:
            Метод возвращает решение сервера и параметры для рекламного модуля Яндекса. Загрузить и показать ролик
            должно приложение, о показе сообщает :meth:`ads_save`.

            Аккаунтам с подпиской реклама не нужна, для них метод возвращает :obj:`None`.

            Структура ответа может отличаться от описанной.

        Args:
            next_track_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор следующего трека.
            prev_track_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор предыдущего трека.
            from_ (:obj:`str`, optional): Место, из которого запущено воспроизведение.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AfterTrackAd` | :obj:`None`: Реклама после трека или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/after-track'

        params: Dict[str, Any] = {'from': from_, 'types': 'ad'}
        if next_track_id is not None:
            params['nextTrackId'] = next_track_id
        if prev_track_id is not None:
            params['prevTrackId'] = prev_track_id

        result = self._request.get(url, params, *args, **kwargs)

        return AfterTrackAd.de_json(result, self)

    @log
    def ads_save(
        self,
        track_id: Union[str, int],
        from_: str = 'mobile-landing-origin-default',
        type_: str = 'ad',
        **kwargs: Any,
    ) -> bool:
        """Отправка отчёта о показанной рекламе.

        Note:
            Вызывайте метод только после того, как реклама действительно воспроизведена.

            Известные значения `type_`: `ad`.

            Структура ответа может отличаться от описанной.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека, после которого показана реклама.
            from_ (:obj:`str`, optional): Место, из которого запущено воспроизведение.
            type_ (:obj:`str`, optional): Тип показанного.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/ads/save-ads'

        params = {'from': from_, 'trackId': track_id, 'type': type_}

        _ = self._request.post(url, params=params, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`ads_after_track`
    adsAfterTrack = ads_after_track
    #: Псевдоним для :attr:`ads_save`
    adsSave = ads_save
