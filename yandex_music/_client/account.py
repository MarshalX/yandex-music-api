################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/account.py. DON'T EDIT IT BY HANDS #
################################################################################################

from typing import TYPE_CHECKING, Any, Dict, Optional, Union

from typing_extensions import Self

from yandex_music import (
    AccountAbout,
    Experiments,
    ExperimentsDetails,
    FamilyInviteInfo,
    PermissionAlerts,
    PromoCodeStatus,
    Settings,
    Status,
    UserSettings,
)
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class AccountMixin(ClientBase):
    """Аккаунт.

    Миксин для методов, связанных с аккаунтом и настройками.
    """

    _request: 'Request'

    @log
    def init(self, *args: Any, **kwargs: Any) -> Self:
        """Получение информации об аккаунте, использующейся в других запросах.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Client`: клиент Yandex Music.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        self.me = self.account_status(*args, **kwargs)
        if self.me is not None and self.me.account is not None:
            self.account_uid = self.me.account.uid
        return self

    @log
    def account_status(self, *args: Any, **kwargs: Any) -> Optional[Status]:
        """Получение статуса аккаунта. Нет обязательных параметров.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Status` | :obj:`None`: Информация об аккаунте если он валиден, иначе :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/status'

        result = self._request.get(url, *args, **kwargs)

        return Status.de_json(result, self)

    @log
    def account_settings(self, *args: Any, **kwargs: Any) -> Optional[UserSettings]:
        """Получение настроек текущего пользователя.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.UserSettings` | :obj:`None`: Настройки пользователя если аккаунт валиден,
                иначе :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/settings'

        result = self._request.get(url, *args, **kwargs)

        return UserSettings.de_json(result, self)

    @log
    def account_settings_set(
        self,
        param: Optional[str] = None,
        value: Optional[Union[str, int, bool]] = None,
        data: Optional[Dict[str, Any]] = None,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[UserSettings]:
        """Изменение настроек текущего пользователя.

        Note:
            Доступные названия параметров есть поля в классе :class:`yandex_music.UserSettings`, только в CamelCase.

        Args:
            param (:obj:`str`): Название параметра для изменения.
            value (:obj:`str` | :obj:`int` | :obj:`bool`): Значение параметра.
            data (:obj:`dict`): Словарь параметров и значений для множественного изменения.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.UserSettings` | :obj:`None`: Настройки пользователя или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/settings'

        if (data is None or len(data) == 0) and param is not None and param != '':
            data = {param: str(value)}

        result = self._request.post(url, data, *args, **kwargs)

        return UserSettings.de_json(result, self)

    @log
    def settings(self, *args: Any, **kwargs: Any) -> Optional[Settings]:
        """Получение предложений по покупке. Нет обязательных параметров.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Settings` | :obj:`None`: Информацию о предлагаемых продуктах если аккаунт валиден
                или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/settings'

        result = self._request.get(url, *args, **kwargs)

        return Settings.de_json(result, self)

    @log
    def permission_alerts(self, *args: Any, **kwargs: Any) -> Optional[PermissionAlerts]:
        """Получение оповещений. Нет обязательных параметров.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PermissionAlerts` | :obj:`None`: Оповещения если аккаунт валиден или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/permission-alerts'

        result = self._request.get(url, *args, **kwargs)

        return PermissionAlerts.de_json(result, self)

    @log
    def account_experiments(self, *args: Any, **kwargs: Any) -> Optional[Experiments]:
        """Получение значений экспериментальных функций аккаунта.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Experiments` | :obj:`None`: Состояние экспериментальных функций или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/experiments'

        result = self._request.get(url, *args, **kwargs)

        return Experiments.de_json(result, self)

    @log
    def account_experiments_details(self, *args: Any, **kwargs: Any) -> Optional[ExperimentsDetails]:
        """Получение детальной информации об экспериментальных функциях аккаунта.

        Note:
            В отличие от :meth:`account_experiments`, в ответе для каждого эксперимента
            возвращается не только выбранная группа, но и её параметры конфигурации.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ExperimentsDetails` | :obj:`None`: Детальные значения
                экспериментов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/experiments/details'

        result = self._request.get(url, *args, **kwargs)

        return ExperimentsDetails.de_json(result, self)

    @log
    def consume_promo_code(
        self, code: str, language: Optional[str] = None, *args: Any, **kwargs: Any
    ) -> Optional[PromoCodeStatus]:
        """Активация промо-кода.

        Note:
            Доступные языки: en, uz, uk, us, ru, kk, hy.

        Args:
            code (:obj:`str`): Промо-код.
            language (:obj:`str`, optional): Язык ответа API в ISO 639-1. По умолчанию язык клиента.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PromoCodeStatus` | :obj:`None`: Информация об активации промо-кода или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/consume-promo-code'

        if language is None or language == '':
            language = self.language

        result = self._request.post(url, {'code': code, 'language': language}, *args, **kwargs)

        return PromoCodeStatus.de_json(result, self)

    @log
    def account_about(self, *args: Any, **kwargs: Any) -> Optional[AccountAbout]:
        """Получение краткой информации об аккаунте.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.AccountAbout` | :obj:`None`: Краткая информация об аккаунте или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/about'

        result = self._request.get(url, *args, **kwargs)

        return AccountAbout.de_json(result, self)

    @log
    def account_family_invite_info(self, invite_id: str, *args: Any, **kwargs: Any) -> Optional[FamilyInviteInfo]:
        """Получение информации о приглашении в семейную подписку.

        Args:
            invite_id (:obj:`str`): Уникальный идентификатор приглашения.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FamilyInviteInfo` | :obj:`None`: Информация о приглашении или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/family/invite-info/{invite_id}/'

        result = self._request.get(url, *args, **kwargs)

        return FamilyInviteInfo.de_json(result, self)

    @log
    def account_family_accept_invite(self, invite_id: str, **kwargs: Any) -> bool:
        """Принятие приглашения в семейную подписку.

        Args:
            invite_id (:obj:`str`): Уникальный идентификатор приглашения.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/account/family/accept-invite/{invite_id}'

        _ = self._request.post(url, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`account_status`
    accountStatus = account_status
    #: Псевдоним для :attr:`account_settings`
    accountSettings = account_settings
    #: Псевдоним для :attr:`account_settings_set`
    accountSettingsSet = account_settings_set
    #: Псевдоним для :attr:`permission_alerts`
    permissionAlerts = permission_alerts
    #: Псевдоним для :attr:`account_experiments`
    accountExperiments = account_experiments
    #: Псевдоним для :attr:`account_experiments_details`
    accountExperimentsDetails = account_experiments_details
    #: Псевдоним для :attr:`consume_promo_code`
    consumePromoCode = consume_promo_code
    #: Псевдоним для :attr:`account_about`
    accountAbout = account_about
    #: Псевдоним для :attr:`account_family_invite_info`
    accountFamilyInviteInfo = account_family_invite_info
    #: Псевдоним для :attr:`account_family_accept_invite`
    accountFamilyAcceptInvite = account_family_accept_invite
