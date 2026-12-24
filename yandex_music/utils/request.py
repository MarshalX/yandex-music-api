"""Синхронный HTTP-клиент."""

import socket
from contextlib import contextmanager
from functools import partial
from http import HTTPStatus
from http.client import HTTPException, HTTPResponse
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, Generator, Iterator, Optional, Union

from yandex_music.exceptions import NetworkError, TimedOutError
from yandex_music.utils.range_response import BLOCK_SIZE, SMALL_BLOCK_SIZE, RangeResponse, parse_file_size
from yandex_music.utils.request_base import (
    DEFAULT_TIMEOUT,
    HEADERS,
    USER_AGENT,
    DefaultTimeout,
    NoContent,
    RequestBase,
    TimeoutType,
    default_timeout,
)
from yandex_music.utils.schema_mismatch import set_current_endpoint
from yandex_music.utils.upload_file import UPLOAD_TIMEOUT, UploadFileType, encode_upload_form, get_upload_headers

if TYPE_CHECKING:
    from requests import Response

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
    """Вспомогательный класс для выполнения запросов.

    Предоставляет методы для выполнения POST и GET запросов, скачивания файлов.

    Args:
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
        headers (:obj:`dict`, optional): Заголовки передаваемые с каждым запросом.
        proxy_url (:obj:`str`, optional): Прокси.
        json_backend (:obj:`yandex_music.utils.json_backend.JsonBackend`, optional): JSON библиотека.
    """

    def _request_wrapper(self, *args: Any, **kwargs: Any) -> bytes:
        """Обёртка над запросом библиотеки `requests`.

        Note:
            Добавляет необходимые заголовки для запроса, обрабатывает статус коды, следит за таймаутом, кидает
            необходимые исключения, возвращает ответ. Передаёт пользовательские аргументы в запрос.

        Args:
            *args: Произвольные аргументы для `requests.request`.
            **kwargs: Произвольные ключевые аргументы для `requests.request`.

        Returns:
            :obj:`bytes`: Тело ответа.

        Raises:
            :class:`yandex_music.exceptions.TimedOutError`: При превышении времени ожидания.
            :class:`yandex_music.exceptions.UnauthorizedError`: При невалидном токене,
                долгом ожидании прямой ссылки на файл.
            :class:`yandex_music.exceptions.BadRequestError`: При неправильном запросе.
            :class:`yandex_music.exceptions.NetworkError`: При проблемах с сетью.
        """
        import requests

        set_current_endpoint(*args[:2])
        kwargs = self._prepare_kwargs(kwargs)

        try:
            resp = requests.request(*args, **kwargs)  # noqa: S113
        except requests.Timeout as e:
            raise TimedOutError from e
        except requests.RequestException as e:
            raise NetworkError(e) from e

        if not HTTPStatus.OK <= resp.status_code < HTTPStatus.MULTIPLE_CHOICES:
            self._handle_error_response(resp.status_code, resp.content)

        return NoContent() if resp.status_code == HTTPStatus.NO_CONTENT else resp.content

    def get(
        self, url: str, params: Optional[Dict[str, Any]] = None, timeout: 'TimeoutType' = default_timeout, **kwargs: Any
    ) -> Optional['JSONType']:
        """Отправка GET запроса.

        Args:
            url (:obj:`str`): Адрес для запроса.
            params (:obj:`str`): GET параметры для запроса.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `requests.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        headers = {**self.headers, **kwargs.pop('headers', {})}
        result = self._request_wrapper(
            'GET', url, params=params, headers=headers, proxies=self.proxies, timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    def post(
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
            **kwargs: Произвольные ключевые аргументы для `requests.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа или :obj:`None`, если оно пустое.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        headers = {**self.headers, **kwargs.pop('headers', {})}
        result = self._request_wrapper(
            'POST', url, headers=headers, proxies=self.proxies, data=data, timeout=timeout, **kwargs
        )
        if allow_empty and len(result) == 0:
            return None

        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    def upload(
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
            **kwargs: Произвольные ключевые аргументы для `requests.request`. Заголовки из `headers` дополняют
                остальные.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :obj:`TypeError`: Если тип файла не поддерживается или он открыт в текстовом режиме.
            :obj:`ValueError`: Если название файла не передано и его нельзя определить.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        form = encode_upload_form(field, file, filename)
        client_headers: Dict[str, str] = self.headers if with_authorization else {}
        headers = get_upload_headers(form, client_headers, kwargs.pop('headers', {}))
        result = self._request_wrapper(
            'POST', url, headers=headers, proxies=self.proxies, data=form.body, timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    def put(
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
            **kwargs: Произвольные ключевые аргументы для `requests.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        result = self._request_wrapper(
            'PUT', url, headers=self.headers, proxies=self.proxies, json=json, timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    def delete(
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
            **kwargs: Произвольные ключевые аргументы для `requests.request`.

        Returns:
            :obj:`JSONType`: Обработанное тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        result = self._request_wrapper(
            'DELETE', url, headers=self.headers, proxies=self.proxies, json=json, timeout=timeout, **kwargs
        )
        response = self._parse(result)
        if response is not None:
            return response.get_result()

        return None

    def retrieve(self, url: str, timeout: 'TimeoutType' = default_timeout, **kwargs: Any) -> bytes:
        """Отправка GET запроса и получение содержимого без обработки (парсинга).

        Args:
            url (:obj:`str`): Адрес для запроса.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `requests.request`.

        Returns:
            :obj:`bytes`: Тело ответа.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return self._request_wrapper('GET', url, proxies=self.proxies, timeout=timeout, **kwargs)

    @contextmanager
    def stream_range(
        self, url: str, start: int = 0, timeout: 'TimeoutType' = default_timeout
    ) -> Generator[Optional[RangeResponse[Iterator[bytes]]], None, None]:
        """Отправка GET запроса и получение файла с указанного байта до конца по блокам.

        Note:
            Соединение закрывается при выходе из контекста.

        Args:
            url (:obj:`str`): Адрес для запроса.
            start (:obj:`int`, optional): Номер первого байта.
            timeout (:obj:`int` | :obj:`float`): Время ожидания соединения и каждой порции данных в секундах.

        Yields:
            :obj:`yandex_music.utils.range_response.RangeResponse` | :obj:`None`: Часть файла или :obj:`None`, если
                `start` за концом файла.

        Raises:
            :class:`yandex_music.exceptions.TimedOutError`: При превышении времени ожидания.
            :class:`yandex_music.exceptions.UnauthorizedError`: При истёкшей ссылке.
            :class:`yandex_music.exceptions.NetworkError`: При проблемах с сетью.
            :class:`yandex_music.exceptions.YandexMusicError`: Если сервер вернул не ту часть файла.
        """
        import requests
        from urllib3.exceptions import HTTPError, ReadTimeoutError

        set_current_endpoint('GET', url)

        try:
            with requests.get(
                url,
                headers=self._get_range_headers(start),
                proxies=self.proxies,
                timeout=self._get_timeout(timeout),
                stream=True,
            ) as resp:
                if resp.status_code == HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE:
                    yield None
                    return

                if not HTTPStatus.OK <= resp.status_code < HTTPStatus.MULTIPLE_CHOICES:
                    self._handle_error_response(resp.status_code, resp.content)

                size = parse_file_size(resp.status_code, resp.headers, start)
                yield RangeResponse(size, self._iter_received(resp))
        except (requests.Timeout, ReadTimeoutError) as e:
            raise TimedOutError from e
        except requests.RequestException as e:
            if isinstance(e.__context__, ReadTimeoutError) or self._is_proxy_timeout(e):
                raise TimedOutError from e

            raise NetworkError(e) from e
        except HTTPError as e:
            raise NetworkError(e) from e

    @staticmethod
    def _is_proxy_timeout(error: Exception) -> bool:
        """Проверяет, что прокси не ответил за отведённое время.

        Note:
            `urllib3` до версии 2 сообщает об этом как об обычной ошибке прокси.

        Args:
            error (:obj:`Exception`): Исключение `requests`.

        Returns:
            :obj:`bool`: Вызвана ли ошибка превышением времени ожидания.
        """
        from urllib3.exceptions import MaxRetryError, ProxyError

        source = error.args[0] if len(error.args) > 0 else None
        reason = source.reason if isinstance(source, MaxRetryError) else None
        return isinstance(reason, ProxyError) and isinstance(reason.original_error, socket.timeout)

    @staticmethod
    def _iter_received(resp: 'Response') -> Iterator[bytes]:
        """Чтение тела ответа без ожидания полного блока, чтобы при обрыве не потерять полученные данные.

        Note:
            В `urllib3` до версии 2.2 нет `read1`, тогда тело читается напрямую из ответа `http.client`.

        Args:
            resp (:obj:`requests.Response`): Ответ сервера.

        Yields:
            :obj:`bytes`: Блок данных.

        Raises:
            :class:`yandex_music.exceptions.TimedOutError`: При превышении времени ожидания.
            :class:`yandex_music.exceptions.NetworkError`: При проблемах с сетью.
        """
        original: Optional[HTTPResponse] = getattr(resp.raw, '_original_response', None)

        if hasattr(resp.raw, 'read1'):
            read = partial(resp.raw.read1, BLOCK_SIZE, decode_content=True)
        elif original is not None and 'Content-Encoding' not in resp.headers:
            read = partial(original.read1, BLOCK_SIZE)
        else:
            yield from resp.iter_content(SMALL_BLOCK_SIZE)
            return

        while True:
            try:
                block = read()
            except socket.timeout as e:
                raise TimedOutError from e
            except (HTTPException, OSError) as e:
                raise NetworkError(e) from e

            if len(block) == 0:
                return

            yield block

    def download(self, url: str, filename: str, timeout: 'TimeoutType' = default_timeout, **kwargs: Any) -> None:
        """Отправка запроса на получение содержимого и его запись в файл.

        Args:
            url (:obj:`str`): Адрес для запроса.
            filename (:obj:`str`): Путь и(или) название файла вместе с расширением.
            timeout (:obj:`int` | :obj:`float`): Используется как время ожидания ответа от сервера вместо указанного
                при создании пула.
            **kwargs: Произвольные ключевые аргументы для `requests.request`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        result = self.retrieve(url, timeout=timeout, **kwargs)
        _ = Path(filename).write_bytes(result)
