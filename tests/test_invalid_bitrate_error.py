import asyncio

import pytest

from yandex_music import DownloadInfo, Track
from yandex_music.exceptions import InvalidBitrateError

ERROR = 'aac, 320 kbps'


@pytest.fixture
def mp3_track() -> Track:
    download_info = DownloadInfo('mp3', 320, False, False, 'https://example.com/info', False)
    track = Track('12345')
    track.download_info = [download_info]

    return track


class TestInvalidBitrateError:
    def test_download(self, mp3_track: Track) -> None:
        with pytest.raises(InvalidBitrateError, match=ERROR):
            mp3_track.download('track.aac', 'aac', 320)

    def test_download_bytes(self, mp3_track: Track) -> None:
        with pytest.raises(InvalidBitrateError, match=ERROR):
            _ = mp3_track.download_bytes('aac', 320)

    def test_download_async(self, mp3_track: Track) -> None:
        with pytest.raises(InvalidBitrateError, match=ERROR):
            asyncio.run(mp3_track.download_async('track.aac', 'aac', 320))

    def test_download_bytes_async(self, mp3_track: Track) -> None:
        with pytest.raises(InvalidBitrateError, match=ERROR):
            _ = asyncio.run(mp3_track.download_bytes_async('aac', 320))
