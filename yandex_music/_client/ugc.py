############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/ugc.py. DON'T EDIT IT BY HANDS #
############################################################################################

from typing import TYPE_CHECKING, Any, Optional, Union

from yandex_music import UgcUpload
from yandex_music._client import log
from yandex_music._client_base import ClientBase, UserIdType
from yandex_music.exceptions import BadRequestError
from yandex_music.utils.upload_file import UPLOAD_TIMEOUT, UploadFileType

if TYPE_CHECKING:
    from yandex_music.utils.request import Request
    from yandex_music.utils.request_base import TimeoutType


class UgcMixin(ClientBase):
    """Собственные треки.

    Миксин для методов, связанных с загрузкой собственных треков.
    """

    _request: 'Request'

    @log
    def ugc_upload_url(
        self,
        filename: str,
        kind: Union[str, int],
        visibility: Optional[str] = None,
        user_id: UserIdType = None,
        **kwargs: Any,
    ) -> Optional[UgcUpload]:
        """Получение адреса для загрузки собственного трека в плейлист.

        Note:
            Известные значения для аргумента `visibility`: `private`, `public`.

            Файл отправляется следующим шагом через :meth:`ugc_upload_file`.

        Args:
            filename (:obj:`str`): Название файла с расширением.
            kind (:obj:`str` | :obj:`int`): Уникальный идентификатор плейлиста пользователя.
            visibility (:obj:`str`, optional): Видимость трека для других пользователей.
            user_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор пользователя. Если не указан
                используется ID текущего пользователя.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.UgcUpload` | :obj:`None`: Адреса для загрузки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.BadRequestError`: Загрузка невозможна, например `TOO_MANY_FILES`.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        if user_id is None and self.account_uid is not None:
            user_id = self.account_uid

        url = f'{self.base_url}/loader/upload-url'

        params = {'uid': user_id, 'playlist-id': f'{user_id}:{kind}', 'path': filename}
        if visibility is not None:
            params['visibility'] = visibility

        result = self._request.post(url, params=params, **kwargs)

        if isinstance(result, str):
            raise BadRequestError(result)

        return UgcUpload.de_json(result, self)

    @log
    def ugc_upload_file(
        self,
        upload: UgcUpload,
        file: UploadFileType,
        filename: Optional[str] = None,
        timeout: 'TimeoutType' = UPLOAD_TIMEOUT,
        **kwargs: Any,
    ) -> bool:
        """Загрузка файла собственного трека.

        Note:
            Файл целиком читается в память.

            Токен и заголовки клиента на адрес загрузки не отправляются.

            После загрузки сервер обрабатывает файл, это занимает немного времени. Трек появляется в плейлисте
            не сразу.

            Удалить загруженный трек библиотека не позволяет. После удаления плейлиста он остаётся на сервере.

        Args:
            upload (:obj:`yandex_music.UgcUpload`): Адреса из :meth:`ugc_upload_url`.
            file (:obj:`yandex_music.utils.upload_file.UploadFileType`): Содержимое, путь или открытый в
                двоичном режиме файл.
            filename (:obj:`str`, optional): Название файла с расширением. По умолчанию берётся из пути.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания загрузки в секундах.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :obj:`TypeError`: Тип файла не поддерживается или он открыт в текстовом режиме.
            :obj:`ValueError`: Нет адреса загрузки или не удалось определить название файла.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        if upload.post_target is None or upload.post_target == '':
            raise ValueError('upload has no post_target')

        _ = self._request.upload(
            upload.post_target, 'file', file, filename, timeout, with_authorization=False, **kwargs
        )

        return True

    @log
    def ugc_track_change(self, track_id: str, artist: str, title: str, **kwargs: Any) -> bool:
        """Изменение исполнителя и названия собственного трека.

        Args:
            track_id (:obj:`str`): Уникальный идентификатор трека.
            artist (:obj:`str`): Имя исполнителя.
            title (:obj:`str`): Название трека.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/ugc/tracks/{track_id}/change'

        _ = self._request.post(url, json={'artist': artist, 'title': title}, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`ugc_upload_url`
    ugcUploadUrl = ugc_upload_url
    #: Псевдоним для :attr:`ugc_upload_file`
    ugcUploadFile = ugc_upload_file
    #: Псевдоним для :attr:`ugc_track_change`
    ugcTrackChange = ugc_track_change
