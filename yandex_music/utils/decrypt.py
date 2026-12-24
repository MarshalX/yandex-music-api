"""Расшифровка аудиофайлов."""

from yandex_music.exceptions import YandexMusicError

AES_BLOCK_SIZE = 16


class TrackDecryptor:
    """Последовательная расшифровка аудиофайла, полученного со способом доставки `encraw`.

    Note:
        Используется AES-128 в режиме CTR с нулевым начальным значением счётчика. Режим позволяет начать
        с любого байта файла.

        Требуется пакет `cryptography`: ``pip install "yandex-music[crypto]"``.

    Args:
        key (:obj:`str`): Ключ в шестнадцатеричном виде из :attr:`yandex_music.FileDownloadInfo.key`.
        start (:obj:`int`, optional): Номер байта файла, с которого начинаются данные.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Если не установлен пакет `cryptography`.
    """

    def __init__(self, key: str, start: int = 0) -> None:
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        except ImportError as e:
            raise YandexMusicError('Decryption requires cryptography: pip install "yandex-music[crypto]"') from e

        block_number, block_offset = divmod(start, AES_BLOCK_SIZE)
        counter = block_number.to_bytes(AES_BLOCK_SIZE, 'big')

        self._decryptor = Cipher(algorithms.AES(bytes.fromhex(key)), modes.CTR(counter)).decryptor()
        _ = self._decryptor.update(bytes(block_offset))

    def decrypt(self, data: bytes) -> bytes:
        """Расшифровывает следующую часть файла.

        Args:
            data (:obj:`bytes`): Зашифрованные данные, идущие сразу после предыдущей части.

        Returns:
            :obj:`bytes`: Расшифрованные данные той же длины.
        """
        return self._decryptor.update(data)


def decrypt_track(data: bytes, key: str) -> bytes:
    """Расшифровывает аудиофайл, полученный со способом доставки `encraw`.

    Note:
        Используется AES-128 в режиме CTR с нулевым начальным значением счётчика.

        Требуется пакет `cryptography`: ``pip install "yandex-music[crypto]"``.

    Args:
        data (:obj:`bytes`): Зашифрованное содержимое файла.
        key (:obj:`str`): Ключ в шестнадцатеричном виде из :attr:`yandex_music.FileDownloadInfo.key`.

    Returns:
        :obj:`bytes`: Расшифрованное содержимое файла.

    Raises:
        :class:`yandex_music.exceptions.YandexMusicError`: Если не установлен пакет `cryptography`.
    """
    return TrackDecryptor(key).decrypt(data)
