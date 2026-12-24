"""Подготовка файлов к загрузке на сервер."""

import mimetypes
import os
import secrets
from pathlib import Path
from typing import BinaryIO, Dict, NamedTuple, Optional, Union

UPLOAD_TIMEOUT = 400
""":obj:`int`: Время ожидания загрузки файла в секундах."""

UploadFileType = Union[bytes, bytearray, memoryview, str, 'os.PathLike[str]', BinaryIO]


class UploadFile(NamedTuple):
    """Файл, готовый к загрузке.

    Attributes:
        name (:obj:`str`): Название файла с расширением.
        content (:obj:`bytes`): Содержимое файла.
    """

    name: str
    content: bytes


class UploadForm(NamedTuple):
    """Форма `multipart/form-data` с файлом.

    Attributes:
        content_type (:obj:`str`): Значение заголовка `Content-Type`.
        body (:obj:`bytes`): Тело запроса.
    """

    content_type: str
    body: bytes


def get_upload_filename(file: UploadFileType, filename: Optional[str] = None) -> str:
    """Определение названия загружаемого файла.

    Args:
        file (:obj:`yandex_music.utils.upload_file.UploadFileType`): Содержимое, путь или открытый в
            двоичном режиме файл.
        filename (:obj:`str`, optional): Название файла с расширением. По умолчанию берётся из пути.

    Returns:
        :obj:`str`: Название файла с расширением.

    Raises:
        :obj:`ValueError`: Если название не передано и его нельзя определить.
    """
    if filename is not None and filename != '':
        return filename

    path = file if isinstance(file, (str, os.PathLike)) else getattr(file, 'name', None)
    if isinstance(path, (str, os.PathLike)) and Path(path).name != '':
        return Path(path).name

    raise ValueError('filename is required when it can not be detected from file')


def read_upload_file(file: UploadFileType, filename: Optional[str] = None) -> UploadFile:
    """Чтение загружаемого файла.

    Args:
        file (:obj:`yandex_music.utils.upload_file.UploadFileType`): Содержимое, путь или открытый в
            двоичном режиме файл.
        filename (:obj:`str`, optional): Название файла с расширением. По умолчанию берётся из пути.

    Returns:
        :obj:`yandex_music.utils.upload_file.UploadFile`: Файл, готовый к загрузке.

    Raises:
        :obj:`TypeError`: Если тип файла не поддерживается или он открыт в текстовом режиме.
        :obj:`ValueError`: Если название не передано и его нельзя определить.
    """
    name = get_upload_filename(file, filename)

    if isinstance(file, (bytes, bytearray, memoryview)):
        return UploadFile(name, bytes(file))

    if isinstance(file, (str, os.PathLike)):
        return UploadFile(name, Path(file).read_bytes())

    content = file.read() if hasattr(file, 'read') else None
    if not isinstance(content, bytes):
        raise TypeError('file must be bytes, a path or a file opened in binary mode')

    return UploadFile(name, content)


def _escape_parameter(value: str) -> str:
    """Экранирование параметра заголовка части формы, как в браузерах и `urllib3`.

    Args:
        value (:obj:`str`): Значение параметра.

    Returns:
        :obj:`str`: Значение без переводов строк и кавычек.
    """
    return value.replace('\n', '%0A').replace('\r', '%0D').replace('"', '%22')


def encode_upload_form(field: str, file: UploadFileType, filename: Optional[str] = None) -> UploadForm:
    """Сборка формы `multipart/form-data` с одним файлом.

    Note:
        Файл целиком читается в память. Тип содержимого определяется по расширению.

    Args:
        field (:obj:`str`): Название поля формы.
        file (:obj:`yandex_music.utils.upload_file.UploadFileType`): Содержимое, путь или открытый в
            двоичном режиме файл.
        filename (:obj:`str`, optional): Название файла с расширением. По умолчанию берётся из пути.

    Returns:
        :obj:`yandex_music.utils.upload_file.UploadForm`: Форма, готовая к отправке.

    Raises:
        :obj:`TypeError`: Если тип файла не поддерживается или он открыт в текстовом режиме.
        :obj:`ValueError`: Если название не передано и его нельзя определить.
    """
    upload_file = read_upload_file(file, filename)
    content_type = mimetypes.guess_type(upload_file.name)[0]
    if content_type is None:
        content_type = 'application/octet-stream'

    boundary = secrets.token_hex(16)
    head = (
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="{_escape_parameter(field)}"; '
        f'filename="{_escape_parameter(upload_file.name)}"\r\n'
        f'Content-Type: {content_type}\r\n\r\n'
    )
    body = b''.join((head.encode('UTF-8'), upload_file.content, f'\r\n--{boundary}--\r\n'.encode()))

    return UploadForm(f'multipart/form-data; boundary={boundary}', body)


def get_upload_headers(form: UploadForm, *headers: Dict[str, str]) -> Dict[str, str]:
    """Объединение заголовков запроса с типом формы.

    Args:
        form (:obj:`yandex_music.utils.upload_file.UploadForm`): Отправляемая форма.
        *headers (:obj:`dict`): Наборы заголовков, следующий дополняет предыдущий.

    Returns:
        :obj:`dict`: Заголовки запроса.
    """
    merged = {name: value for part in headers for name, value in part.items() if name.lower() != 'content-type'}
    merged['Content-Type'] = form.content_type

    return merged
