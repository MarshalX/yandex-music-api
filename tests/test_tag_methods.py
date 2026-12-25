import asyncio
from typing import Optional
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from yandex_music import Client, ClientAsync, Playlist, PlaylistId, Tag, TagResult

IMAGE = b'fake-image'
DIRECT_URL = 'https://example.com/tag/orig'
IDS = [PlaylistId(uid=12345, kind=1), PlaylistId(uid=67890, kind=2)]
FULL_IDS = ['12345:1', '67890:2']


def _make_tag(og_image: Optional[str], client: Optional[Client] = None) -> Tag:
    return Tag('tag-1', 'тест', 'Тест', '', og_image, client)


def _make_client() -> Client:
    client = Client()
    client._request = MagicMock(retrieve=MagicMock(return_value=IMAGE))
    return client


def _make_async_tag() -> Tag:
    client = ClientAsync()
    client._request = MagicMock(download=AsyncMock(), retrieve=AsyncMock(return_value=IMAGE))
    return Tag('tag-1', 'тест', 'Тест', '', DIRECT_URL, client)


class TestTagImage:
    @pytest.mark.parametrize(
        ('og_image', 'expected'),
        [
            (DIRECT_URL, DIRECT_URL),
            ('example.com/tag/%%', 'https://example.com/tag/100x100'),
            ('https://example.com/tag/%%', 'https://example.com/tag/100x100'),
        ],
    )
    def test_get_og_image_url(self, og_image: str, expected: str) -> None:
        assert _make_tag(og_image).get_og_image_url('100x100') == expected

    def test_download_og_image(self) -> None:
        client = _make_client()

        with patch.object(client.request, 'download') as download:
            _make_tag(DIRECT_URL, client).download_og_image('tag.png')

        download.assert_called_once_with(DIRECT_URL, 'tag.png')

    def test_download_og_image_bytes(self) -> None:
        assert _make_tag(DIRECT_URL, _make_client()).download_og_image_bytes() == IMAGE

    def test_download_og_image_async(self) -> None:
        tag = _make_async_tag()
        assert isinstance(tag.client, ClientAsync)

        with patch.object(tag.client.request, 'download') as download:
            asyncio.run(tag.download_og_image_async('tag.png'))

        download.assert_called_once_with(DIRECT_URL, 'tag.png')

    def test_download_og_image_bytes_async(self) -> None:
        assert asyncio.run(_make_async_tag().download_og_image_bytes_async()) == IMAGE


class TestTagResultPlaylists:
    def test_playlist_ids(self) -> None:
        assert TagResult(IDS).playlist_ids == FULL_IDS

    def test_fetch_playlists(self, playlist: Playlist) -> None:
        client = Client()

        with patch.object(client, 'playlists_list', return_value=[playlist]) as playlists_list:
            result = TagResult(IDS, client=client).fetch_playlists()

        assert result == [playlist]
        playlists_list.assert_called_once_with(FULL_IDS)

    def test_fetch_playlists_async(self, playlist: Playlist) -> None:
        client = ClientAsync()

        with patch.object(client, 'playlists_list', return_value=[playlist]) as playlists_list:
            result = asyncio.run(TagResult(IDS, client=client).fetch_playlists_async())

        assert result == [playlist]
        playlists_list.assert_called_once_with(FULL_IDS)

    def test_fetch_playlists_empty(self) -> None:
        client = Client()

        with patch.object(client, 'playlists_list') as playlists_list:
            assert TagResult([], client=client).fetch_playlists() == []

        playlists_list.assert_not_called()

    def test_fetch_playlists_async_empty(self) -> None:
        client = ClientAsync()

        with patch.object(client, 'playlists_list') as playlists_list:
            assert asyncio.run(TagResult([], client=client).fetch_playlists_async()) == []

        playlists_list.assert_not_called()
