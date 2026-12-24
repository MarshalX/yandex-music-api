################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/library.py. DON'T EDIT IT BY HANDS #
################################################################################################

from typing import TYPE_CHECKING, Any, Dict, Optional, Sequence

from yandex_music import (
    CollectionSync,
    CollectionSyncPlaylistRevision,
    CollectionSyncType,
    JSONType,
    LibraryIds,
)
from yandex_music._client import log
from yandex_music._client_base import ClientBase
from yandex_music.utils.request_body import to_request_body

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class LibraryMixin(ClientBase):
    """Коллекция.

    Миксин для методов, связанных с коллекцией пользователя целиком.
    """

    _request: 'Request'

    @log
    def library_all_ids(self, *args: Any, **kwargs: Any) -> Optional[LibraryIds]:
        """Получение идентификаторов всего, что есть в коллекции.

        Args:
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LibraryIds` | :obj:`None`: Идентификаторы или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/library/all-ids'

        result = self._request.get(url, *args, **kwargs)

        return LibraryIds.de_json(result, self)

    @log
    def collection_sync(
        self,
        revisions: Dict[CollectionSyncType, Optional[int]],
        liked_playlists: Optional[Sequence[CollectionSyncPlaylistRevision]] = None,
        own_playlists: Optional[Sequence[CollectionSyncPlaylistRevision]] = None,
        **kwargs: Any,
    ) -> Optional[CollectionSync]:
        """Получение изменившихся разделов коллекции.

        Note:
            Метод только читает коллекцию. Если переданная ревизия раздела актуальна, в ответе не будет его элементов.
            Иначе раздел возвращается целиком.

            У плейлистов и предсохранений нет общей ревизии, для них передавайте :obj:`None`.

            Собственные плейлисты можно сверить по отдельности через `own_playlists`: плейлисты с актуальной ревизией
            вернутся без треков, а изменённые и не переданные вернутся целиком. Понравившиеся плейлисты всегда
            возвращаются без треков.

        Args:
            revisions (:obj:`dict`): Нужные разделы :class:`yandex_music.CollectionSyncType` и их известные ревизии.
                Значение :obj:`None` запрашивает все элементы раздела.
            liked_playlists (:obj:`list` из :obj:`yandex_music.CollectionSyncPlaylistRevision`, optional): Известные
                понравившиеся плейлисты. Заменяет значение раздела из `revisions`.
            own_playlists (:obj:`list` из :obj:`yandex_music.CollectionSyncPlaylistRevision`, optional): Известные
                собственные плейлисты. Заменяет значение раздела из `revisions`.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.CollectionSync` | :obj:`None`: Разделы коллекции или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/collection/sync'

        body: Dict[str, JSONType] = {
            type_.value: {'revision': revision} if revision is not None else {'allValuesRequired': True}
            for type_, revision in revisions.items()
        }
        if liked_playlists is not None:
            body['likedPlaylists'] = {'playlists': [to_request_body(playlist) for playlist in liked_playlists]}
        if own_playlists is not None:
            body['ownPlaylists'] = {'playlists': [to_request_body(playlist) for playlist in own_playlists]}

        result = self._request.post(url, json=body, **kwargs)

        return CollectionSync.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`library_all_ids`
    libraryAllIds = library_all_ids
    #: Псевдоним для :attr:`collection_sync`
    collectionSync = collection_sync
