import asyncio
from typing import Tuple
from unittest.mock import AsyncMock, MagicMock

import pytest

from yandex_music import (
    ClientAsync,
    WizardCoordinate,
    WizardInitialArtists,
    WizardLikes,
    WizardSelectedArtist,
    WizardSimilarArtists,
    WizardStatus,
)

BASE = 'https://api.music.yandex.net/wizard3'
ARTIST = WizardSelectedArtist(id='12345', coordinate=WizardCoordinate(x=1, y=2))
ARTIST_BODY = {'id': '12345', 'coordinate': {'x': 1, 'y': 2}}


def _make_client(http_method: str, result: object) -> Tuple[ClientAsync, AsyncMock]:
    send = AsyncMock(return_value=result)
    client = ClientAsync()
    client._request = MagicMock(**{http_method: send})
    return client, send


class TestWizardMethods:
    def test_wizard_status(self) -> None:
        client, get = _make_client('get', {'needToPassWizard': True})

        assert asyncio.run(client.wizard_status()) == WizardStatus(need_to_pass_wizard=True)
        get.assert_awaited_once_with(f'{BASE}/is-need-to-pass', {})

    def test_wizard_status_entry_point(self) -> None:
        client, get = _make_client('get', {'needToPassWizard': True})

        _ = asyncio.run(client.wizard_status('RELOGIN'))

        get.assert_awaited_once_with(f'{BASE}/is-need-to-pass', {'entryPoint': 'RELOGIN'})

    def test_wizard_initial_artists(self) -> None:
        client, post = _make_client('post', {'artists': [], 'genres': []})

        result = asyncio.run(client.wizard_initial_artists('rock', matrix_width=3, matrix_height=4))

        assert isinstance(result, WizardInitialArtists)
        body = {'genre': 'rock', 'matrixWidth': 3, 'matrixHeight': 4, 'wizardType': 'VERTICAL'}
        post.assert_awaited_once_with(f'{BASE}/initial-artists', json=body)

    def test_wizard_similar_artists(self) -> None:
        client, post = _make_client('post', {'artists': []})

        result = asyncio.run(client.wizard_similar_artists([ARTIST]))

        assert isinstance(result, WizardSimilarArtists)
        body = {'genre': 'all', 'currentArtists': [ARTIST_BODY], 'wizardType': 'VERTICAL'}
        post.assert_awaited_once_with(f'{BASE}/similar-artists', json=body)

    def test_wizard_similar_artists_by_tap(self) -> None:
        client, post = _make_client('post', {'artists': []})

        result = asyncio.run(client.wizard_similar_artists_by_tap(ARTIST, [ARTIST], wizard_type='BOTH_DIMENSIONS'))

        assert isinstance(result, WizardSimilarArtists)
        body = {
            'genre': 'all',
            'selectedArtist': ARTIST_BODY,
            'currentArtists': [ARTIST_BODY],
            'wizardType': 'BOTH_DIMENSIONS',
        }
        post.assert_awaited_once_with(f'{BASE}/similar-artists-by-tap', json=body)

    @pytest.mark.parametrize('action', ['like', 'unlike'])
    def test_wizard_like_and_unlike(self, action: str) -> None:
        client, post = _make_client('post', {'likedArtists': ['12345']})

        request = client.wizard_like(12345) if action == 'like' else client.wizard_unlike(12345)

        assert asyncio.run(request) == WizardLikes(liked_artists=['12345'])
        post.assert_awaited_once_with(f'{BASE}/{action}', json={'selectedArtist': '12345'})

    def test_wizard_close(self) -> None:
        client, put = _make_client('put', None)

        assert asyncio.run(client.wizard_close()) is True
        put.assert_awaited_once_with(f'{BASE}/close')

    def test_wizard_finish(self) -> None:
        client, get = _make_client('get', None)

        assert asyncio.run(client.wizard_finish()) is True
        get.assert_awaited_once_with(f'{BASE}/finish')
