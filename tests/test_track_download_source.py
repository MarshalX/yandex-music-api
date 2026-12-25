import asyncio
from pathlib import Path
from typing import Dict, Tuple, Type, Union
from unittest.mock import AsyncMock, MagicMock

import pytest

from yandex_music import Client, ClientAsync, JSONType, Track
from yandex_music.exceptions import InvalidBitrateError, NetworkError

TOKEN = 'token'
FILE_URL = 'https://cdn.example.com/get-mp3/abc'
DOWNLOAD_INFO_URL = 'https://storage.example.com/download-info/12345'
XML = b'<download-info><host>cdn.example.com</host><path>/fake/path</path><ts>abc</ts><s>salt</s></download-info>'
NEW_FILE = b'new-mp3-bytes'
LEGACY_FILE = b'legacy-bytes'


def _file_info(bitrate: int) -> Dict[str, JSONType]:
    return {
        'downloadInfo': {
            'trackId': '12345',
            'quality': 'nq' if bitrate == 192 else 'hq',
            'codec': 'mp3',
            'bitrate': bitrate,
            'transport': 'raw',
            'url': FILE_URL,
            'urls': [FILE_URL],
        }
    }


def _legacy_info(codec: str, bitrate: int) -> Dict[str, JSONType]:
    return {
        'codec': codec,
        'bitrateInKbps': bitrate,
        'gain': False,
        'preview': False,
        'downloadInfoUrl': DOWNLOAD_INFO_URL,
        'direct': False,
    }


def _retrieve(url: str, **_: object) -> bytes:
    return {FILE_URL: NEW_FILE, DOWNLOAD_INFO_URL: XML}.get(url, LEGACY_FILE)


def _make_track(
    client_class: Union[Type[Client], Type[ClientAsync]], token: str = TOKEN, file_bitrate: int = 192
) -> Tuple[Track, MagicMock]:
    mock_class = MagicMock if client_class is Client else AsyncMock

    def get(url: str, *_: object, **__: object) -> object:
        if url.endswith('/get-file-info'):
            return _file_info(file_bitrate)
        return [_legacy_info('mp3', 192), _legacy_info('mp3', 320), _legacy_info('aac', 128)]

    request = MagicMock()
    request.get = mock_class(side_effect=get)
    request.retrieve = mock_class(side_effect=_retrieve)

    client = client_class(token)
    client._request = request

    return Track(id='12345', client=client), request


def _download_bytes(
    client_class: Union[Type[Client], Type[ClientAsync]], track: Track, codec: str, bitrate: int
) -> bytes:
    if client_class is Client:
        return track.download_bytes(codec, bitrate, timeout=30)

    return asyncio.run(track.download_bytes_async(codec, bitrate, timeout=30))


@pytest.mark.parametrize('client_class', [Client, ClientAsync])
class TestTrackDownloadSource:
    @pytest.mark.parametrize(('bitrate', 'quality'), [(192, 'nq'), (320, 'hq')])
    def test_mp3_with_token_uses_file_info(
        self, client_class: Union[Type[Client], Type[ClientAsync]], bitrate: int, quality: str
    ) -> None:
        track, request = _make_track(client_class, file_bitrate=bitrate)

        assert _download_bytes(client_class, track, 'mp3', bitrate) == NEW_FILE

        request.get.assert_called_once()
        params: Dict[str, str] = request.get.call_args.kwargs['params']
        assert (params['quality'], params['codecs'], params['transports']) == (quality, 'mp3', 'raw')
        assert request.get.call_args.kwargs['timeout'] == 30
        assert request.retrieve.call_args.kwargs['timeout'] == 30

    @pytest.mark.parametrize(('token', 'codec', 'bitrate'), [('', 'mp3', 192), (TOKEN, 'aac', 128)])
    def test_other_cases_use_download_info(
        self, client_class: Union[Type[Client], Type[ClientAsync]], token: str, codec: str, bitrate: int
    ) -> None:
        track, request = _make_track(client_class, token)

        assert _download_bytes(client_class, track, codec, bitrate) == LEGACY_FILE

        request.get.assert_called_once()
        assert request.get.call_args.args[0].endswith('/download-info')

    def test_lower_bitrate_in_response(self, client_class: Union[Type[Client], Type[ClientAsync]]) -> None:
        track, request = _make_track(client_class, file_bitrate=192)

        with pytest.raises(InvalidBitrateError, match='mp3, 320 kbps'):
            _ = _download_bytes(client_class, track, 'mp3', 320)

        request.get.assert_called_once()
        request.retrieve.assert_not_called()

    def test_error_is_not_hidden(self, client_class: Union[Type[Client], Type[ClientAsync]]) -> None:
        track, request = _make_track(client_class)
        request.get.side_effect = NetworkError('error')

        with pytest.raises(NetworkError, match='error'):
            _ = _download_bytes(client_class, track, 'mp3', 192)

        request.get.assert_called_once()

    def test_download_to_file(self, client_class: Union[Type[Client], Type[ClientAsync]], tmp_path: Path) -> None:
        track, _ = _make_track(client_class)
        path = tmp_path / 'track.mp3'

        if client_class is Client:
            track.download(str(path))
        else:
            asyncio.run(track.download_async(str(path)))

        assert path.read_bytes() == NEW_FILE
