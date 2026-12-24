######################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/radio_regions.py. DON'T EDIT IT BY HANDS #
######################################################################################################

from typing import TYPE_CHECKING, Any, Optional

from yandex_music import RadioRegion, RadioRegions, RadioUserRegion
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class RadioRegionsMixin(ClientBase):
    """Эфирное радио.

    Миксин для методов, связанных с регионами эфирного радио.
    """

    _request: 'Request'

    @log
    def radio_regions(self, *args: Any, **kwargs: Any) -> Optional[RadioRegions]:
        """Получение списка регионов эфирного радио.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RadioRegions` | :obj:`None`: Список регионов или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/radio/v1/regions/landing'

        result = self._request.get(url, *args, **kwargs)

        return RadioRegions.de_json(result, self)

    @log
    def radio_region(self, region_id: str, *args: Any, **kwargs: Any) -> Optional[RadioRegion]:
        """Получение региона эфирного радио.

        Args:
            region_id (:obj:`str`): Уникальный идентификатор региона
                (:attr:`yandex_music.RadioRegion.slug`).
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RadioRegion` | :obj:`None`: Регион или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/radio/v1/regions/{region_id}'

        result = self._request.get(url, *args, **kwargs)

        return RadioRegion.de_json(result, self)

    @log
    def radio_user_region(self, *args: Any, **kwargs: Any) -> Optional[RadioUserRegion]:
        """Получение региона эфирного радио, определённого для пользователя.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.RadioUserRegion` | :obj:`None`: Регион пользователя или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/radio/v1/user/region'

        result = self._request.get(url, *args, **kwargs)

        return RadioUserRegion.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`radio_regions`
    radioRegions = radio_regions
    #: Псевдоним для :attr:`radio_region`
    radioRegion = radio_region
    #: Псевдоним для :attr:`radio_user_region`
    radioUserRegion = radio_user_region
