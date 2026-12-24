######################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/dynamic_pages.py. DON'T EDIT IT BY HANDS #
######################################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import (
    DynamicPageScreen,
    DynamicPageTriggers,
    MainPageCommunication,
    PromoCodeActivation,
    SplashScreen,
)
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class DynamicPagesMixin(ClientBase):
    """Динамические страницы.

    Миксин для методов, связанных с динамическими страницами, заставкой и коммуникациями.
    """

    _request: 'Request'

    @log
    def dynamic_pages_main_page_communication(self, *args: Any, **kwargs: Any) -> Optional[MainPageCommunication]:
        """Получение коммуникации на главной странице.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.MainPageCommunication` | :obj:`None`: Коммуникация на главной странице или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/main-page-communication'

        result = self._request.get(url, *args, **kwargs)

        return MainPageCommunication.de_json(result, self)

    @log
    def dynamic_pages_splash(self, *args: Any, **kwargs: Any) -> Optional[SplashScreen]:
        """Получение заставки приложения.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.SplashScreen` | :obj:`None`: Заставка или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/splash'

        result = self._request.get(url, *args, **kwargs)

        return SplashScreen.de_json(result, self)

    @log
    def dynamic_pages_screen(self, screen_id: str, *args: Any, **kwargs: Any) -> Optional[DynamicPageScreen]:
        """Получение экрана динамической страницы.

        Args:
            screen_id (:obj:`str`): Уникальный идентификатор экрана.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.DynamicPageScreen` | :obj:`None`: Экран или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/div-screens/{screen_id}'

        result = self._request.get(url, *args, **kwargs)

        return DynamicPageScreen.de_json(result, self)

    @log
    def dynamic_pages_trigger(self, anchor_id: str, *args: Any, **kwargs: Any) -> Optional[DynamicPageTriggers]:
        """Получение триггеров одного якоря.

        Note:
            Известные якоря веб-версии: ``music-web-on-start-bar-bellow``, ``music-web-on-start-fullscreen``.

        Args:
            anchor_id (:obj:`str`): Уникальный идентификатор якоря.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.DynamicPageTriggers` | :obj:`None`: Триггеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/trigger/polling/{anchor_id}'

        result = self._request.get(url, *args, **kwargs)

        return DynamicPageTriggers.de_json(result, self)

    @log
    def dynamic_pages_triggers(self, anchor_ids: List[str], **kwargs: Any) -> Optional[DynamicPageTriggers]:
        """Получение триггеров нескольких якорей.

        Args:
            anchor_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы якорей.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.DynamicPageTriggers` | :obj:`None`: Триггеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/trigger/polling'

        body = {'anchorIds': anchor_ids}

        result = self._request.post(url, json=body, **kwargs)

        return DynamicPageTriggers.de_json(result, self)

    @log
    def dynamic_pages_triggers_v2(self, anchor_ids: List[str], **kwargs: Any) -> Optional[DynamicPageTriggers]:
        """Получение триггеров нескольких якорей, вторая версия API.

        Args:
            anchor_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы якорей.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.DynamicPageTriggers` | :obj:`None`: Триггеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/v2/trigger/polling'

        body = {'anchorIds': anchor_ids}

        result = self._request.post(url, json=body, **kwargs)

        return DynamicPageTriggers.de_json(result, self)

    @log
    def dynamic_pages_triggers_v3(
        self,
        anchor_ids: List[str],
        target_domain: Optional[Dict[str, List[str]]] = None,
        **kwargs: Any,
    ) -> Optional[DynamicPageTriggers]:
        """Получение триггеров нескольких якорей, третья версия API.

        Args:
            anchor_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы якорей.
            target_domain (:obj:`dict`, optional): Домены, для которых запрашиваются триггеры.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.DynamicPageTriggers` | :obj:`None`: Триггеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/v3/trigger/polling'

        body: Dict[str, Union[List[str], Dict[str, List[str]]]] = {'anchorIds': anchor_ids}
        if target_domain is not None:
            body['targetDomain'] = target_domain

        result = self._request.post(url, json=body, **kwargs)

        return DynamicPageTriggers.de_json(result, self)

    @log
    def dynamic_pages_trigger_shown(self, anchor_ids: List[str], screen_id: str, **kwargs: Any) -> bool:
        """Отправка события показа триггера.

        Args:
            anchor_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы якорей.
            screen_id (:obj:`str`): Уникальный идентификатор экрана из триггера.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/trigger/shown'

        body = {'anchorIds': anchor_ids, 'screenId': screen_id}

        _ = self._request.post(url, json=body, **kwargs)

        return True

    @log
    def dynamic_pages_trigger_shown_v2(
        self, anchor_ids: List[str], feedback_token: str, **kwargs: Any
    ) -> Optional[DynamicPageTriggers]:
        """Отправка события показа триггера, вторая версия API.

        Args:
            anchor_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы якорей.
            feedback_token (:obj:`str`): Токен обратной связи из триггера.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.DynamicPageTriggers` | :obj:`None`: Следующие триггеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/v2/trigger/shown'

        body = {'anchorIds': anchor_ids, 'feedbackToken': feedback_token}

        result = self._request.post(url, json=body, **kwargs)

        return DynamicPageTriggers.de_json(result, self)

    @log
    def dynamic_pages_trigger_shown_v3(self, feedback_token: str, **kwargs: Any) -> bool:
        """Отправка события показа триггера, третья версия API.

        Args:
            feedback_token (:obj:`str`): Токен обратной связи из триггера.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/v3/trigger/shown'

        body = {'feedbackToken': feedback_token}

        _ = self._request.post(url, json=body, allow_empty=True, **kwargs)

        return True

    @log
    def dynamic_pages_trigger_action(
        self,
        anchor_ids: List[str],
        screen_id: str,
        action_id: str,
        **kwargs: Any,
    ) -> bool:
        """Отправка действия пользователя с триггером.

        Args:
            anchor_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы якорей.
            screen_id (:obj:`str`): Уникальный идентификатор экрана из триггера.
            action_id (:obj:`str`): Уникальный идентификатор действия из кнопки.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/trigger/action'

        body = {'anchorIds': anchor_ids, 'screenId': screen_id, 'actionId': action_id}

        _ = self._request.post(url, json=body, **kwargs)

        return True

    @log
    def dynamic_pages_trigger_action_v2(
        self,
        anchor_ids: List[str],
        action_id: str,
        feedback_token: str,
        **kwargs: Any,
    ) -> Optional[DynamicPageTriggers]:
        """Отправка действия пользователя с триггером, вторая версия API.

        Args:
            anchor_ids (:obj:`list` из :obj:`str`): Уникальные идентификаторы якорей.
            action_id (:obj:`str`): Уникальный идентификатор действия из кнопки.
            feedback_token (:obj:`str`): Токен обратной связи из триггера.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.DynamicPageTriggers` | :obj:`None`: Следующие триггеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/v2/trigger/action'

        body = {'anchorIds': anchor_ids, 'actionId': action_id, 'feedbackToken': feedback_token}

        result = self._request.post(url, json=body, **kwargs)

        return DynamicPageTriggers.de_json(result, self)

    @log
    def dynamic_pages_trigger_action_v3(self, action_id: str, feedback_token: str, **kwargs: Any) -> bool:
        """Отправка действия пользователя с триггером, третья версия API.

        Args:
            action_id (:obj:`str`): Уникальный идентификатор действия из кнопки.
            feedback_token (:obj:`str`): Токен обратной связи из триггера.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/v3/trigger/action'

        body = {'actionId': action_id, 'feedbackToken': feedback_token}

        _ = self._request.post(url, json=body, allow_empty=True, **kwargs)

        return True

    @log
    def dynamic_pages_promo_code_status(self, variant_tag: str, **kwargs: Any) -> Optional[PromoCodeActivation]:
        """Получение состояния активации промокода.

        Args:
            variant_tag (:obj:`str`): Метка варианта активации.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PromoCodeActivation` | :obj:`None`: Состояние активации или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/promocodes/status'

        body = {'variantTag': variant_tag}

        result = self._request.post(url, json=body, **kwargs)

        return PromoCodeActivation.de_json(result, self)

    @log
    def dynamic_pages_promo_code_consume(self, session_id: str, **kwargs: Any) -> Optional[PromoCodeActivation]:
        """Активация промокода.

        Args:
            session_id (:obj:`str`): Уникальный идентификатор сессии активации.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PromoCodeActivation` | :obj:`None`: Состояние активации или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/dynamic-pages/promocodes/consume'

        body = {'sessionId': session_id}

        result = self._request.post(url, json=body, **kwargs)

        return PromoCodeActivation.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`dynamic_pages_main_page_communication`
    dynamicPagesMainPageCommunication = dynamic_pages_main_page_communication
    #: Псевдоним для :attr:`dynamic_pages_splash`
    dynamicPagesSplash = dynamic_pages_splash
    #: Псевдоним для :attr:`dynamic_pages_screen`
    dynamicPagesScreen = dynamic_pages_screen
    #: Псевдоним для :attr:`dynamic_pages_trigger`
    dynamicPagesTrigger = dynamic_pages_trigger
    #: Псевдоним для :attr:`dynamic_pages_triggers`
    dynamicPagesTriggers = dynamic_pages_triggers
    #: Псевдоним для :attr:`dynamic_pages_triggers_v2`
    dynamicPagesTriggersV2 = dynamic_pages_triggers_v2
    #: Псевдоним для :attr:`dynamic_pages_triggers_v3`
    dynamicPagesTriggersV3 = dynamic_pages_triggers_v3
    #: Псевдоним для :attr:`dynamic_pages_trigger_shown`
    dynamicPagesTriggerShown = dynamic_pages_trigger_shown
    #: Псевдоним для :attr:`dynamic_pages_trigger_shown_v2`
    dynamicPagesTriggerShownV2 = dynamic_pages_trigger_shown_v2
    #: Псевдоним для :attr:`dynamic_pages_trigger_shown_v3`
    dynamicPagesTriggerShownV3 = dynamic_pages_trigger_shown_v3
    #: Псевдоним для :attr:`dynamic_pages_trigger_action`
    dynamicPagesTriggerAction = dynamic_pages_trigger_action
    #: Псевдоним для :attr:`dynamic_pages_trigger_action_v2`
    dynamicPagesTriggerActionV2 = dynamic_pages_trigger_action_v2
    #: Псевдоним для :attr:`dynamic_pages_trigger_action_v3`
    dynamicPagesTriggerActionV3 = dynamic_pages_trigger_action_v3
    #: Псевдоним для :attr:`dynamic_pages_promo_code_status`
    dynamicPagesPromoCodeStatus = dynamic_pages_promo_code_status
    #: Псевдоним для :attr:`dynamic_pages_promo_code_consume`
    dynamicPagesPromoCodeConsume = dynamic_pages_promo_code_consume
