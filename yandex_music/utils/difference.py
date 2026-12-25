"""Операции изменения плейлиста."""

from enum import Enum
from typing import Dict, List, Optional, Sequence, Union

from yandex_music import TrackId, TrackShort
from yandex_music.exceptions import IdMissingError
from yandex_music.utils.json_backend import JsonBackend, get_default_json_backend

TrackIdData = Dict[str, Union[str, int]]
TrackIdSource = Union[TrackIdData, TrackId, TrackShort, str]
OperationData = Dict[str, Union[str, int, List[TrackIdData]]]


def _get_album_id(track: TrackShort) -> Union[str, int]:
    if track.album_id is not None and track.album_id != '':
        return track.album_id

    if track.track is not None and len(track.track.albums) > 0 and track.track.albums[0].id is not None:
        return track.track.albums[0].id

    raise IdMissingError('Album ID is required')


def _to_track_id_data(track: TrackIdSource) -> TrackIdData:
    if isinstance(track, str):
        track_id, _, album_id = track.partition(':')
        if track_id == '' or album_id == '':
            raise IdMissingError(f'Expected track ID in format "id:album_id", got "{track}"')

        return {'id': track_id, 'albumId': album_id}

    if isinstance(track, TrackId):
        track_number = track.track_id if track.track_id is not None and track.track_id != 0 else track.id
        if track_number is None or track.album_id is None:
            raise IdMissingError('Both track ID and album ID are required')

        return {'id': track_number, 'albumId': track.album_id}

    if isinstance(track, TrackShort):
        return {'id': track.id, 'albumId': _get_album_id(track)}

    return {'id': track['id'], 'albumId': track['album_id']}


class Operation(Enum):
    """Класс перечисления типов операций для изменения плейлиста.

    Note:
        Существует две операции: вставка, удаление.
    """

    INSERT = 'insert'
    DELETE = 'delete'


class Difference:
    """Класс, представляющий обёртку над созданием данных для запроса изменения плейлиста.

    Note:
        Результатом является перечень (массив) операций, которые будут применены к плейлисту.

        Индексы во всех операциях считаются по исходному плейлисту: предыдущие операции их не сдвигают.

        Конечной разницей (набором операций) является JSON, который будет отправлен в теле запроса.

    Attributes:
        operations (:obj:`list` из :obj:`dict`): Перечень операция для изменения плейлиста.
    """

    def __init__(self) -> None:
        self.operations: List[OperationData] = []

    def to_json(self, json_backend: Optional[JsonBackend] = None) -> str:
        """Сериализация всех операций над плейлистом.

        Args:
            json_backend (:obj:`yandex_music.utils.json_backend.JsonBackend`, optional): JSON библиотека.
                По умолчанию используется глобальная.

        Returns:
            :obj:`str`: Сформированное тело для запроса.
        """
        backend = json_backend if json_backend is not None else get_default_json_backend()
        return backend.dumps(self.operations)

    def add_delete(self, from_: int, to: int) -> 'Difference':
        """Добавление операции удаления.

        Note:
            Передаётся диапазон для удаления треков.

        Args:
            from_ (:obj:`int`): С какого индекса.
            to (:obj:`int`): По какой индекс.

        Returns:
            :obj:`yandex_music.utils.difference.Difference`: Набор операций над плейлистом.
        """
        operation: OperationData = {'op': Operation.DELETE.value, 'from': from_, 'to': to}

        self.operations.append(operation)
        return self

    def add_insert(self, at: int, tracks: Union[TrackIdSource, Sequence[TrackIdSource]]) -> 'Difference':
        """Добавление операции вставки.

        Note:
            Трек передаётся как словарь с ключами `id` и `album_id`, как :obj:`yandex_music.TrackId`,
            как :obj:`yandex_music.TrackShort` или как строка `id:album_id`.

            Повторная вставка с тем же `at` дополняет прежнюю операцию: треки идут в порядке добавления.

        Args:
            at (:obj:`int`): Индекс для вставки.
            tracks (:obj:`dict` | :obj:`yandex_music.TrackId` | :obj:`str` | :obj:`list`): Трек или список треков.

        Returns:
            :obj:`yandex_music.utils.difference.Difference`: Набор операций над плейлистом.

        Raises:
            :class:`yandex_music.exceptions.IdMissingError`: Если в строке, в :obj:`yandex_music.TrackId`
                или в :obj:`yandex_music.TrackShort` нет ID трека или альбома.
        """
        sources = tracks if isinstance(tracks, Sequence) and not isinstance(tracks, str) else [tracks]
        operation_tracks = [_to_track_id_data(track) for track in sources]
        for existing in self.operations:
            existing_tracks = existing.get('tracks')
            if existing.get('at') == at and isinstance(existing_tracks, list):
                existing_tracks.extend(operation_tracks)
                return self

        operation: OperationData = {'op': Operation.INSERT.value, 'at': at, 'tracks': operation_tracks}

        self.operations.append(operation)
        return self
