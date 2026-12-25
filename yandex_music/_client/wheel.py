##############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/wheel.py. DON'T EDIT IT BY HANDS #
##############################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional

from yandex_music import JSONType, Wheel, WheelContext, WheelFeedback
from yandex_music._client import log
from yandex_music._client_base import ClientBase
from yandex_music.utils.request_body import to_request_body

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


def _context_body(context: WheelContext) -> Dict[str, JSONType]:
    body = to_request_body(context)
    if context.data is not None:
        body['data'] = to_request_body(context.data)

    return body


def _feedback_body(feedback: WheelFeedback) -> Dict[str, JSONType]:
    body = to_request_body(feedback)
    if feedback.item is not None:
        body['item'] = to_request_body(feedback.item)

    return body


class WheelMixin(ClientBase):
    """Колесо рекомендаций.

    Миксин для методов, связанных с колесом рекомендаций.
    """

    _request: 'Request'

    @log
    def wheel(
        self,
        context: Optional[WheelContext] = None,
        feedbacks: Optional[List[WheelFeedback]] = None,
        **kwargs: Any,
    ) -> Optional[Wheel]:
        """Получение нового колеса рекомендаций.

        Note:
            Работа `feedbacks` не гарантируется.

        Args:
            context (:obj:`yandex_music.WheelContext`, optional): Контекст воспроизведения. По умолчанию пустой.
            feedbacks (:obj:`list` из :obj:`yandex_music.WheelFeedback`, optional): Обратная связь по прошлым колёсам.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Wheel` | :obj:`None`: Колесо или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wheel/new'

        if context is None:
            context = WheelContext(type='EMPTY')
        if feedbacks is None:
            feedbacks = []

        body = {
            'context': _context_body(context),
            'feedbacks': [_feedback_body(feedback) for feedback in feedbacks],
        }

        result = self._request.post(url, json=body, **kwargs)

        return Wheel.de_json(result, self)

    @log
    def wheel_feedbacks(
        self,
        feedbacks: List[WheelFeedback],
        **kwargs: Any,
    ) -> bool:
        """Отправка обратной связи по колесу.

        Note:
            Структура ответа может отличаться от описанной.

        Args:
            feedbacks (:obj:`list` из :obj:`yandex_music.WheelFeedback`): Обратная связь.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wheel/feedbacks'

        body: Dict[str, Any] = {'feedbacks': [_feedback_body(feedback) for feedback in feedbacks]}

        _ = self._request.post(url, json=body, allow_empty=True, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`wheel_feedbacks`
    wheelFeedbacks = wheel_feedbacks
