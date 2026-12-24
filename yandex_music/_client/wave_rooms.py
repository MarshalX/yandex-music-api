###################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/wave_rooms.py. DON'T EDIT IT BY HANDS #
###################################################################################################

from typing import TYPE_CHECKING, Any, List, Optional, Union

from yandex_music import WaveRoom, WaveRoomReference
from yandex_music._client import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class WaveRoomsMixin(ClientBase):
    """Комнаты.

    Миксин для методов, связанных с комнатами для совместного прослушивания волны.
    """

    _request: 'Request'

    @log
    def wave_rooms(self, *args: Any, **kwargs: Any) -> List[WaveRoom]:
        """Получение комнат пользователя.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.WaveRoom`: Комнаты.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/rooms'

        result = self._request.get(url, *args, **kwargs)

        return list(WaveRoom.de_list(result, self))

    @log
    def wave_room_create(self, **kwargs: Any) -> Optional[WaveRoom]:
        """Создание комнаты.

        Note:
            При превышении числа комнат API отвечает ошибкой `ROOM_LIMIT_EXCEEDED`.

        Args:
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveRoom` | :obj:`None`: Созданная комната или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/rooms'

        result = self._request.post(url, **kwargs)

        return WaveRoom.de_json(result, self)

    @log
    def wave_room(self, room_id: str, *args: Any, **kwargs: Any) -> Optional[WaveRoom]:
        """Получение комнаты.

        Args:
            room_id (:obj:`str`): Уникальный идентификатор комнаты.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveRoom` | :obj:`None`: Комната или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/rooms/{room_id}'

        result = self._request.get(url, *args, **kwargs)

        return WaveRoom.de_json(result, self)

    @log
    def wave_room_rename(self, room_id: str, name: str, **kwargs: Any) -> Optional[WaveRoom]:
        """Переименование комнаты.

        Args:
            room_id (:obj:`str`): Уникальный идентификатор комнаты.
            name (:obj:`str`): Новое название.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveRoom` | :obj:`None`: Изменённая комната или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/rooms/{room_id}'

        body = {'name': name}

        result = self._request.put(url, json=body, **kwargs)

        return WaveRoom.de_json(result, self)

    @log
    def wave_room_enter(self, room_id: str, **kwargs: Any) -> Optional[WaveRoom]:
        """Вход в комнату.

        Note:
            Если комната с этим участником уже есть, API отвечает ошибкой `ROOM_DUPLICATION`.

        Args:
            room_id (:obj:`str`): Уникальный идентификатор комнаты.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveRoom` | :obj:`None`: Комната или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/rooms/{room_id}/enter'

        result = self._request.put(url, **kwargs)

        return WaveRoom.de_json(result, self)

    @log
    def wave_room_exit(self, room_id: str, **kwargs: Any) -> bool:
        """Выход из комнаты.

        Args:
            room_id (:obj:`str`): Уникальный идентификатор комнаты.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/rooms/{room_id}/exit'

        _ = self._request.put(url, **kwargs)

        return True

    @log
    def wave_room_resolve(self, seeds: Union[str, List[str]], **kwargs: Any) -> Optional[WaveRoomReference]:
        """Поиск комнаты по сидам её волны.

        Args:
            seeds (:obj:`str` | :obj:`list` из :obj:`str`): Сиды совместной волны, по одному от каждого из
                двух пользователей.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.WaveRoomReference` | :obj:`None`: Идентификатор комнаты или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/wave/rooms/resolve'

        body = {'seeds': [seeds] if isinstance(seeds, str) else seeds}

        result = self._request.put(url, json=body, **kwargs)

        return WaveRoomReference.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`wave_rooms`
    waveRooms = wave_rooms
    #: Псевдоним для :attr:`wave_room_create`
    waveRoomCreate = wave_room_create
    #: Псевдоним для :attr:`wave_room`
    waveRoom = wave_room
    #: Псевдоним для :attr:`wave_room_rename`
    waveRoomRename = wave_room_rename
    #: Псевдоним для :attr:`wave_room_enter`
    waveRoomEnter = wave_room_enter
    #: Псевдоним для :attr:`wave_room_exit`
    waveRoomExit = wave_room_exit
    #: Псевдоним для :attr:`wave_room_resolve`
    waveRoomResolve = wave_room_resolve
