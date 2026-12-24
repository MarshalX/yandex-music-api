import asyncio
from typing import List, Tuple
from unittest.mock import AsyncMock, MagicMock

from yandex_music import (
    ClientAsync,
    RadioRegion,
    RadioRegions,
    RadioUserRegion,
    RotorCachedTrack,
    RotorCacheRecommendation,
    RotorOfflineRecommender,
    RotorSessionInfo,
)

BASE = 'https://api.music.yandex.net'


def _make_client(http_method: str, result: object) -> Tuple[ClientAsync, AsyncMock]:
    send = AsyncMock(return_value=result)
    client = ClientAsync()
    client._request = MagicMock(**{http_method: send})
    return client, send


class TestRadioRegionMethods:
    def test_radio_regions(self) -> None:
        client, get = _make_client('get', {'regions': [{'slug': 'test-region'}]})

        assert asyncio.run(client.radio_regions()) == RadioRegions(regions=[RadioRegion(slug='test-region')])
        get.assert_awaited_once_with(f'{BASE}/radio/v1/regions/landing')

    def test_radio_region(self) -> None:
        client, get = _make_client('get', {'slug': 'test-region'})

        assert asyncio.run(client.radio_region('test-region')) == RadioRegion(slug='test-region')
        get.assert_awaited_once_with(f'{BASE}/radio/v1/regions/test-region')

    def test_radio_user_region(self) -> None:
        client, get = _make_client('get', {'region': {'slug': 'test-region'}})

        assert asyncio.run(client.radio_user_region()) == RadioUserRegion(region=RadioRegion(slug='test-region'))
        get.assert_awaited_once_with(f'{BASE}/radio/v1/user/region')


class TestRotorMethods:
    def test_rotor_session_info(self) -> None:
        client, get = _make_client('get', {'id': 'session-1', 'acceptedSeeds': ['genre:rock']})

        result = asyncio.run(client.rotor_session_info('session-1'))

        assert isinstance(result, RotorSessionInfo)
        assert result.accepted_seeds == ['genre:rock']
        get.assert_awaited_once_with(f'{BASE}/rotor/session/session-1', {'includeWaveModel': 'true'})

    def test_rotor_cache_recommendation(self) -> None:
        client, post = _make_client('post', {'tracksToAdd': ['12345'], 'tracksToDelete': []})
        track = RotorCachedTrack(id='67890', timestamp=1577836800)
        no_tracks: List[RotorCachedTrack] = []

        result = asyncio.run(client.rotor_cache_recommendation([track], no_tracks, no_tracks, 100, 10, 20, 'nq'))

        assert isinstance(result, RotorCacheRecommendation)
        body = {
            'userCachedTracks': [{'id': '67890', 'timestamp': 1577836800}],
            'autoCachedLikedTracks': no_tracks,
            'smartCachedTracks': no_tracks,
            'smartCacheStorageTotalSizeMb': 100,
            'smartCacheStorageOccupiedSizeMb': 10,
            'totalOccupiedSizeMb': 20,
            'currentQuality': 'nq',
        }
        post.assert_awaited_once_with(f'{BASE}/rotor/get-cache-recommendation', json=body)

    def test_rotor_offline_recommender(self) -> None:
        client, post = _make_client('post', {'offlineRecommenderSource': [1, 2, 3]})

        result = asyncio.run(client.rotor_offline_recommender(['1'], ['2'], ['3']))

        assert result == RotorOfflineRecommender(offline_recommender_source=[1, 2, 3])
        body = {'autoCachedLikedTracks': ['1'], 'autoCachedRecommenderTracks': ['2'], 'userCachedTracks': ['3']}
        post.assert_awaited_once_with(f'{BASE}/rotor/get-offline-recommender', json=body)
