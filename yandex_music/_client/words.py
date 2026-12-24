##############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/words.py. DON'T EDIT IT BY HANDS #
##############################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import TrackWordsCards, WordsBigCard, WordsBigCardContext, WordsCardFeedback, WordsViewedBigCard
from yandex_music._client import log
from yandex_music._client_base import ClientBase
from yandex_music.utils.request_body import to_request_body

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class WordsMixin(ClientBase):
    """Карточки со словами.

    Миксин для методов, связанных с карточками со словами о треках.
    """

    _request: 'Request'

    @log
    def words_cards(
        self,
        track_ids: List[Union[str, int]],
        viewed_cards: Optional[List[str]] = None,
        viewed_big_cards: Optional[List[WordsViewedBigCard]] = None,
        action_provider: Optional[str] = None,
        seeds: Optional[List[str]] = None,
        locations: Optional[str] = None,
        **kwargs: Any,
    ) -> List[TrackWordsCards]:
        """Получение карточек со словами для треков.

        Note:
            Известные значения `action_provider`: `alice`, `lumen`.

            Структура ответа может отличаться от описанной.

        Args:
            track_ids (:obj:`list` из :obj:`str` | :obj:`int`): Уникальные идентификаторы треков.
            viewed_cards (:obj:`list` из :obj:`str`, optional): Уникальные идентификаторы просмотренных карточек.
            viewed_big_cards (:obj:`list` из :obj:`yandex_music.WordsViewedBigCard`, optional): Просмотренные большие
                карточки.
            action_provider (:obj:`str`, optional): Источник действий.
            seeds (:obj:`list` из :obj:`str`, optional): Сиды волны.
            locations (:obj:`str`, optional): Места показа.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.TrackWordsCards`: Карточки треков.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/words/cards'

        params: Dict[str, Any] = {}
        if locations is not None:
            params['locations'] = locations

        body: Dict[str, Any] = {'trackIds': track_ids}
        if viewed_cards is not None:
            body['viewedCards'] = viewed_cards
        if viewed_big_cards is not None:
            body['viewedBigCards'] = [to_request_body(item) for item in viewed_big_cards]
        if action_provider is not None:
            body['actionProvider'] = action_provider
        if seeds is not None:
            body['waveContext'] = {'seeds': seeds}

        result = self._request.post(url, params=params, json=body, **kwargs)

        return list(TrackWordsCards.de_list(result, self))

    @log
    def words_cards_feedback(
        self,
        feedback: List[WordsCardFeedback],
        **kwargs: Any,
    ) -> bool:
        """Отправка оценок карточек со словами.

        Note:
            Структура ответа может отличаться от описанной.

        Args:
            feedback (:obj:`list` из :obj:`yandex_music.WordsCardFeedback`): Оценки карточек.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/words/cards/feedback'

        body: Dict[str, Any] = {'feedback': [to_request_body(item) for item in feedback]}

        _ = self._request.put(url, json=body, **kwargs)

        return True

    @log
    def words_big_cards(
        self,
        big_card_ids: List[str],
        big_card_contexts: Optional[List[WordsBigCardContext]] = None,
        action_provider: Optional[str] = None,
        **kwargs: Any,
    ) -> List[WordsBigCard]:
        """Получение больших карточек со словами.

        Note:
            Известные значения `action_provider`: `alice`, `lumen`.

            Структура ответа может отличаться от описанной.

        Args:
            big_card_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы больших карточек.
            big_card_contexts (:obj:`list` из :obj:`yandex_music.WordsBigCardContext`, optional): Места показа карточек.
            action_provider (:obj:`str`, optional): Источник действий.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.WordsBigCard`: Большие карточки.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/words/big-cards'

        body: Dict[str, Any] = {'bigCardIds': big_card_ids}
        if big_card_contexts is not None:
            body['bigCardContexts'] = [to_request_body(item) for item in big_card_contexts]
        if action_provider is not None:
            body['actionProvider'] = action_provider

        result = self._request.post(url, json=body, **kwargs)

        return list(WordsBigCard.de_list(result, self))

    # camelCase псевдонимы

    #: Псевдоним для :attr:`words_cards`
    wordsCards = words_cards
    #: Псевдоним для :attr:`words_cards_feedback`
    wordsCardsFeedback = words_cards_feedback
    #: Псевдоним для :attr:`words_big_cards`
    wordsBigCards = words_big_cards
