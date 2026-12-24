##################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/informers.py. DON'T EDIT IT BY HANDS #
##################################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional

from yandex_music import PlayerInformers, PlayerInformerTrack
from yandex_music._client import log
from yandex_music._client_base import ClientBase
from yandex_music.utils.request_body import to_request_body

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class InformersMixin(ClientBase):
    """Информеры плеера.

    Миксин для методов, связанных с информерами плеера.
    """

    _request: 'Request'

    @log
    def player_informers(
        self,
        tracks: List[PlayerInformerTrack],
        locations: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[PlayerInformers]:
        """Получение информеров плеера.

        Note:
            Структура ответа может отличаться от описанной.

        Args:
            tracks (:obj:`list` из :obj:`yandex_music.PlayerInformerTrack`): Треки.
            locations (:obj:`str`, optional): Места показа.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.PlayerInformers` | :obj:`None`: Информеры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/player-informers'

        params: Dict[str, Any] = {}
        if locations is not None:
            params['locations'] = locations

        body: Dict[str, Any] = {'tracks': [to_request_body(item) for item in tracks]}

        result = self._request.post(url, params=params, json=body, **kwargs)

        return PlayerInformers.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`player_informers`
    playerInformers = player_informers
