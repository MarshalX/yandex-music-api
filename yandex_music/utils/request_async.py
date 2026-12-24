"""Асинхронный HTTP-клиент."""

import asyncio
from contextlib import asynccontextmanager
from http import HTTPStatus
from io import BytesIO
from typing import TYPE_CHECKING, Any, AsyncGenerator, AsyncIterator, Dict, Optional, Union, cast

from typing_extensions import override

from yandex_music.exceptions import NetworkError, TimedOutError
from yandex_music.utils.range_response import BLOCK_SIZE, RangeResponse, parse_file_size
from yandex_music.utils.request_base import (
    DEFAULT_TIMEOUT,
    HEADERS,
    USER_AGENT,
    DefaultTimeout,
    NoContent,
    RequestBase,
    TimeoutType,
    _KwargsT,
    default_timeout,
)
from yandex_music.utils.schema_mismatch import set_current_endpoint
from yandex_music.utils.upload_file import UPLOAD_TIMEOUT, UploadFileType, encode_upload_form, get_upload_headers

if TYPE_CHECKING:
    from yandex_music import JSONType


__all__ = [
    'DEFAULT_TIMEOUT',
    'HEADERS',
    'USER_AGENT',
    'DefaultTimeout',
    'Request',
    'TimeoutType',
    'default_timeout',
]


class Request(RequestBase):
    """Вспомогательный класс для выполнения асинхронных запросов.

    Предоставляет методы для выполнения POST и GET запросов, скачивания файлов.

    Args:
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
        headers (:obj:`dict`, optional): Заголовки передаваемые с каждым запросом.
        proxy_url (:obj:`str`, optional): Прокси.
        json_backend (:obj:`yandex_music.utils.json_backend.JsonBackend`, optional): JSON библиотека.
    """

    @override
    def _prepare_kwargs(self, kwargs: _KwargsT) -> _KwargsT:
        """Подготовка аргументов для запроса.

        Note:
            Оборачивает timeout в aiohttp.ClientTimeout.

        Args:
            kwargs: Ключевые аргументы запроса.

        Returns:
            :obj:`dict`: Подготовленные аргументы.
        """
        import aiohttp

        kwargs = super()._prepare_kwargs(kwargs)
        kwargs['timeout'] = aiohttp.ClientTimeout(total=cast('Optional[float]', kwargs['timeout']))
        return kwargs

    async def _request_wrapper(self, *args: Any, **kwargs: Any) -> bytes:
        """Обёртка над запросом библиотеки `aiohttp`.

        Note:
            Добавляет необходимые заголовки для запроса, обрабатывает статус коды, следит за таймаутом, кидает
            необходимые исключения, возвращает ответ. Передаёт пользовательские аргументы в запрос.

        Args:
            *args: Произвольные аргументы для `aiohttp.request`.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`.

        Returns:
            :obj:`bytes`: Тело ответа.

        Raises:
            :class:`yandex_music.exceptions.TimedOutError`: При превышении времени ожидания.
            :class:`yandex_music.exceptions.UnauthorizedError`: При невалидном токене,
                долгом ожидании прямой ссылки на файл.
            :class:`yandex_music.exceptions.BadRequestError`: При неправильном запросе.
            :class:`yandex_music.exceptions.NetworkError`: При проблемах с сетью.
        """
        import aiohttp

        set_current_endpoint(*args[:2])
        kwargs = self._prepare_kwargs(kwargs)

        try:
            async with aiohttp.request(*args, **kwargs) as _resp:
                resp = _resp
                content = await resp.content.read()
        except asyncio.TimeoutError as e:
            raise TimedOutError from e
        except aiohttp.ClientError as e:
            raise NetworkError(e) from e

        if not HTTPStatus.OK <= resp.status < HTTPStatus.MULTIPLE_CHOICES:
            self._handle_error_response(resp.status, content)

        return NoContent() if resp.status == HTTPStatus.NO_CONTENT else content

    async def get(
        self, url: str, params: Optional[Dict[str, Any]] = None, timeout: 'TimeoutType' = default_timeout, **kwargs: Any
    ) -> Optional['JSONType']:
        """Отправка GET запроса.

        Args:
            url (:obj:`str`): Адрес для запроса.
            params (:obj:`str`): GET параметры для запроса.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        headers = {**self.headers, **kwargs.pop('headers', {})}
        result = await self._request_wrapper(
            'GET', url, params=params, headers=headers, proxy=self.proxy_url, timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    async def post(
        self,
        url: str,
        data: Optional[Union[Dict[str, Any], str, bytes]] = None,
        timeout: 'TimeoutType' = default_timeout,
        allow_empty: bool = False,
        **kwargs: Any,
    ) -> Optional['JSONType']:
        """Отправка POST запроса.

        Args:
            url (:obj:`str`): Адрес для запроса.
            data (:obj:`dict` | :obj:`str` | :obj:`bytes`): POST тело запроса.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            allow_empty (:obj:`bool`, optional): Не считать ошибкой успешный ответ с пустым телом.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа или :obj:`None`, если оно пустое.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        headers = {**self.headers, **kwargs.pop('headers', {})}
        result = await self._request_wrapper(
            'POST', url, headers=headers, proxy=self.proxy_url, data=data, timeout=timeout, **kwargs
        )
        if allow_empty and len(result) == 0:
            return None

        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    async def upload(
        self,
        url: str,
        field: str,
        file: UploadFileType,
        filename: Optional[str] = None,
        timeout: 'TimeoutType' = UPLOAD_TIMEOUT,
        with_authorization: bool = True,
        **kwargs: Any,
    ) -> Optional['JSONType']:
        """Отправка файла POST запросом в формате `multipart/form-data`.

        Note:
            Файл целиком читается в память.

        Args:
            url (:obj:`str`): Адрес для запроса.
            field (:obj:`str`): Название поля формы.
            file (:obj:`yandex_music.utils.upload_file.UploadFileType`): Содержимое, путь или открытый в
                двоичном режиме файл.
            filename (:obj:`str`, optional): Название файла с расширением. По умолчанию берётся из пути.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            with_authorization (:obj:`bool`, optional): Отправлять ли заголовки клиента вместе с токеном. Отключается
                для адресов вне API.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`. Заголовки из `headers` дополняют
                остальные.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :obj:`TypeError`: Если тип файла не поддерживается или он открыт в текстовом режиме.
            :obj:`ValueError`: Если название файла не передано и его нельзя определить.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        form = await asyncio.get_running_loop().run_in_executor(None, encode_upload_form, field, file, filename)
        client_headers: Dict[str, str] = self.headers if with_authorization else {}
        headers = get_upload_headers(form, client_headers, kwargs.pop('headers', {}))
        result = await self._request_wrapper(
            'POST', url, headers=headers, proxy=self.proxy_url, data=BytesIO(form.body), timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    async def put(
        self,
        url: str,
        json: Optional[Dict[str, Any]] = None,
        timeout: 'TimeoutType' = default_timeout,
        **kwargs: Any,
    ) -> Optional['JSONType']:
        """Отправка PUT запроса.

        Args:
            url (:obj:`str`): Адрес для запроса.
            json (:obj:`dict`): JSON тело запроса.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        result = await self._request_wrapper(
            'PUT', url, headers=self.headers, proxy=self.proxy_url, json=json, timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    async def delete(
        self,
        url: str,
        json: Optional[Dict[str, Any]] = None,
        timeout: 'TimeoutType' = default_timeout,
        **kwargs: Any,
    ) -> Optional['JSONType']:
        """Отправка DELETE запроса.

        Args:
            url (:obj:`str`): Адрес для запроса.
            json (:obj:`dict`): JSON тело запроса.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        result = await self._request_wrapper(
            'DELETE', url, headers=self.headers, proxy=self.proxy_url, json=json, timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    async def retrieve(self, url: str, timeout: 'TimeoutType' = default_timeout, **kwargs: Any) -> bytes:
        """Отправка GET запроса и получение содержимого без обработки (парсинга).

        Args:
            url (:obj:`str`): Адрес для запроса.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`.

        Returns:
            :obj:`bytes`: Тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return await self._request_wrapper('GET', url, proxy=self.proxy_url, timeout=timeout, **kwargs)

    @asynccontextmanager
    async def stream_range(
        self, url: str, start: int = 0, timeout: 'TimeoutType' = default_timeout
    ) -> AsyncGenerator[Optional[RangeResponse[AsyncIterator[bytes]]], None]:
        """Отправка GET запроса и получение файла с указанного байта до конца по блокам.

        Note:
            Соединение закрывается при выходе из контекста. В отличие от остальных методов `timeout` не ограничивает всё
            время запроса.

        Args:
            url (:obj:`str`): Адрес для запроса.
            start (:obj:`int`, optional): Номер первого байта.
            timeout (:obj:`int` | :obj:`float`): Время ожидания соединения, включая DNS и прокси, и каждой порции
                данных в секундах.

        Yields:
            :obj:`yandex_music.utils.range_response.RangeResponse` | :obj:`None`: Часть файла или :obj:`None`, если
                `start` за концом файла.

        Raises:
            :class:`yandex_music.exceptions.TimedOutError`: При превышении времени ожидания.
            :class:`yandex_music.exceptions.UnauthorizedError`: При истёкшей ссылке.
            :class:`yandex_music.exceptions.NetworkError`: При проблемах с сетью.
            :class:`yandex_music.exceptions.YandexMusicError`: Если сервер вернул не ту часть файла.
        """
        import aiohttp

        set_current_endpoint('GET', url)
        seconds = self._get_timeout(timeout)

        try:
            async with aiohttp.request(
                'GET',
                url,
                headers=self._get_range_headers(start),
                proxy=self.proxy_url,
                timeout=aiohttp.ClientTimeout(total=None, connect=seconds, sock_connect=seconds, sock_read=seconds),
            ) as resp:
                if resp.status == HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE:
                    yield None
                    return

                if not HTTPStatus.OK <= resp.status < HTTPStatus.MULTIPLE_CHOICES:
                    self._handle_error_response(resp.status, await resp.read())

                size = parse_file_size(resp.status, resp.headers, start)
                yield RangeResponse(size, resp.content.iter_chunked(BLOCK_SIZE))
        except asyncio.TimeoutError as e:
            raise TimedOutError from e
        except aiohttp.ClientError as e:
            raise NetworkError(e) from e

    async def download(self, url: str, filename: str, timeout: 'TimeoutType' = default_timeout, **kwargs: Any) -> None:
        """Отправка запроса на получение содержимого и его запись в файл.

        Args:
            url (:obj:`str`): Адрес для запроса.
            filename (:obj:`str`): Путь и(или) название файла вместе с расширением.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `aiohttp.request`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        import aiofiles

        result = await self.retrieve(url, timeout=timeout, **kwargs)
        async with aiofiles.open(filename, 'wb') as f:
            await f.write(result)
