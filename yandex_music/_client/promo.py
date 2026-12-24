##############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/promo.py. DON'T EDIT IT BY HANDS #
##############################################################################################

from typing import TYPE_CHECKING, Any, Dict, Optional, Union

from yandex_music import PromoAlbum, PromoBanners, PromoCards
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class PromoMixin(ClientBase):
    """Продвижение альбомов.

    Миксин для методов, связанных с рекламным продвижением альбомов.
    """

    _request: 'Request'

    @log
    def promo_album(
        self,
        album_id: Union[str, int],
        campaign_id: Optional[str] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[PromoAlbum]:
        """Получение сведений о продвижении альбома.

        Note:
            Проверен только ответ для альбома без активного продвижения.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            campaign_id (:obj:`str`, optional): Уникальный идентификатор кампании.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PromoAlbum` | :obj:`None`: Продвижение альбома или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/promo/albums/{album_id}'

        params: Dict[str, Any] = {}
        if campaign_id is not None:
            params['campaignId'] = campaign_id

        result = self._request.get(url, params, *args, **kwargs)

        return PromoAlbum.de_json(result, self)

    @log
    def promo_feedback(
        self,
        reaction: str,
        yclid: Optional[str] = None,
        campaign_id: Optional[str] = None,
        track_id: Optional[Union[str, int]] = None,
        **kwargs: Any,
    ) -> bool:
        """Отправка реакции на рекламное продвижение.

        Note:
            Известные значения `reaction`: `like`, `dislike`.

            Структура ответа может отличаться от описанной.

        Args:
            reaction (:obj:`str`): Реакция.
            yclid (:obj:`str`, optional): Уникальный идентификатор рекламного клика.
            campaign_id (:obj:`str`, optional): Уникальный идентификатор кампании.
            track_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор трека.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/promo/feedback'

        body: Dict[str, Any] = {'reaction': reaction}
        if yclid is not None:
            body['yclid'] = yclid
        if campaign_id is not None:
            body['campaignId'] = campaign_id
        if track_id is not None:
            body['trackId'] = track_id

        _ = self._request.post(url, json=body, **kwargs)

        return True

    @log
    def promo_block_banners(
        self,
        deduplicate_new_releases: Optional[bool] = None,
        imp_id: Optional[str] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[PromoBanners]:
        """Получение рекламных баннеров альбомов.

        Note:
            Поля баннера могут отличаться от описанных.

        Args:
            deduplicate_new_releases (:obj:`bool`, optional): Исключать ли новинки, показанные в других блоках.
            imp_id (:obj:`str`, optional): Уникальный идентификатор показа.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PromoBanners` | :obj:`None`: Баннеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/promo/block/banners'

        params: Dict[str, Any] = {}
        if deduplicate_new_releases is not None:
            params['deduplicateNewReleases'] = str(deduplicate_new_releases).lower()
        if imp_id is not None:
            params['impId'] = imp_id

        result = self._request.get(url, params, *args, **kwargs)

        return PromoBanners.de_json(result, self)

    @log
    def promo_cards(
        self,
        cards_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[PromoCards]:
        """Получение набора промо карточек.

        Note:
            Известные значения `cards_id`: `audio_quality_formats`.

        Args:
            cards_id (:obj:`str`): Уникальный идентификатор набора.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PromoCards` | :obj:`None`: Карточки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/rewind/cards/promo/{cards_id}'

        result = self._request.get(url, *args, **kwargs)

        return PromoCards.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`promo_album`
    promoAlbum = promo_album
    #: Псевдоним для :attr:`promo_feedback`
    promoFeedback = promo_feedback
    #: Псевдоним для :attr:`promo_block_banners`
    promoBlockBanners = promo_block_banners
    #: Псевдоним для :attr:`promo_cards`
    promoCards = promo_cards
