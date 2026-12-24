import asyncio
from typing import Tuple
from unittest.mock import AsyncMock, MagicMock

import pytest

from yandex_music import (
    ClientAsync,
    CollectionWaves,
    WaveAnimations,
    WaveBatch,
    WaveButton,
    WaveRoom,
    WaveRoomReference,
    WaveShare,
    WaveShareLink,
)

BASE = 'https://api.music.yandex.net'
WAVES = [['artist:12345'], ['genre:rock', 'settingDiversity:discover']]


def _make_client(http_method: str, result: object) -> Tuple[ClientAsync, AsyncMock]:
    send = AsyncMock(return_value=result)
    client = ClientAsync()
    client._request = MagicMock(**{http_method: send})
    return client, send


class TestWaveMethods:
    def test_collection_waves_default(self) -> None:
        client, get = _make_client('get', {'content': []})

        result = asyncio.run(client.collection_waves())

        assert isinstance(result, CollectionWaves)
        get.assert_awaited_once_with(f'{BASE}/collection/v1/waves', {})

    def test_collection_waves_all(self) -> None:
        client, get = _make_client('get', {'content': [], 'nextPageToken': 'token-2'})

        result = asyncio.run(client.collection_waves('liked', 20, 'token-1'))

        assert result is not None
        assert result.next_page_token == 'token-2'
        params = {'filter': 'liked', 'size': 20, 'pageToken': 'token-1'}
        get.assert_awaited_once_with(f'{BASE}/collection/v1/waves', params)

    def test_collection_waves_like(self) -> None:
        client, post = _make_client('post', 'ok')

        assert asyncio.run(client.collection_waves_like(WAVES)) is True
        body = {'waves': [{'seeds': seeds} for seeds in WAVES]}
        post.assert_awaited_once_with(f'{BASE}/collection/v1/waves/like', json=body)

    def test_collection_waves_unlike(self) -> None:
        client, post = _make_client('post', 'ok')

        assert asyncio.run(client.collection_waves_unlike(WAVES)) is True
        body = {'waves': [{'seeds': seeds} for seeds in WAVES]}
        post.assert_awaited_once_with(f'{BASE}/collection/v1/waves/unlike', json=body)

    def test_collection_waves_like_timestamp(self) -> None:
        client, post = _make_client('post', None)
        timestamp = '2020-01-02T03:04:05.678Z'

        assert asyncio.run(client.collection_waves_like(WAVES, timestamp)) is True
        body = {'waves': [{'seeds': seeds, 'timestamp': timestamp} for seeds in WAVES]}
        post.assert_awaited_once_with(f'{BASE}/collection/v1/waves/like', json=body)

    def test_collection_waves_unlike_timestamp(self) -> None:
        client, post = _make_client('post', None)
        timestamp = '2020-01-02T03:04:05.678Z'

        assert asyncio.run(client.collection_waves_unlike(WAVES, timestamp)) is True
        body = {'waves': [{'seeds': seeds, 'timestamp': timestamp} for seeds in WAVES]}
        post.assert_awaited_once_with(f'{BASE}/collection/v1/waves/unlike', json=body)

    def test_waves_batch(self) -> None:
        client, put = _make_client('put', {'waves': [], 'errors': []})

        result = asyncio.run(client.waves_batch(WAVES))

        assert isinstance(result, WaveBatch)
        body = {'waves': [{'waveId': {'seeds': seeds}} for seeds in WAVES]}
        put.assert_awaited_once_with(f'{BASE}/wave/v1/waves/get-batch', json=body)

    def test_wave_share_create(self) -> None:
        client, put = _make_client('put', {'shareId': 'share-1'})

        result = asyncio.run(client.wave_share_create('artist:12345'))

        assert isinstance(result, WaveShareLink)
        assert result.share_id == 'share-1'
        put.assert_awaited_once_with(f'{BASE}/wave/v1/shares', json={'seeds': ['artist:12345']})

    def test_wave_share(self) -> None:
        client, get = _make_client('get', {'data': {'wave': {'name': 'Тестовая волна'}}})

        result = asyncio.run(client.wave_share('share-1'))

        assert isinstance(result, WaveShare)
        assert result.data is not None
        assert result.data.wave is not None
        assert result.data.wave.name == 'Тестовая волна'
        get.assert_awaited_once_with(f'{BASE}/wave/v1/shares/share-1')


class TestWaveRoomMethods:
    def test_wave_rooms(self) -> None:
        client, get = _make_client('get', [{'id': 'room-1'}])

        assert asyncio.run(client.wave_rooms()) == [WaveRoom(id='room-1')]
        get.assert_awaited_once_with(f'{BASE}/wave/rooms')

    def test_wave_room_create(self) -> None:
        client, post = _make_client('post', {'id': 'room-1'})

        assert asyncio.run(client.wave_room_create()) == WaveRoom(id='room-1')
        post.assert_awaited_once_with(f'{BASE}/wave/rooms')

    def test_wave_room_rename(self) -> None:
        client, put = _make_client('put', {'id': 'room-1'})

        assert asyncio.run(client.wave_room_rename('room-1', 'Новое имя')) == WaveRoom(id='room-1')
        put.assert_awaited_once_with(f'{BASE}/wave/rooms/room-1', json={'name': 'Новое имя'})

    @pytest.mark.parametrize('http_method', ['get', 'put'])
    def test_wave_room_get_and_enter(self, http_method: str) -> None:
        client, send = _make_client(http_method, {'id': 'room-1'})

        request = client.wave_room('room-1') if http_method == 'get' else client.wave_room_enter('room-1')

        assert asyncio.run(request) == WaveRoom(id='room-1')
        suffix = '' if http_method == 'get' else '/enter'
        send.assert_awaited_once_with(f'{BASE}/wave/rooms/room-1{suffix}')

    def test_wave_room_exit(self) -> None:
        client, put = _make_client('put', None)

        assert asyncio.run(client.wave_room_exit('room-1')) is True
        put.assert_awaited_once_with(f'{BASE}/wave/rooms/room-1/exit')

    def test_wave_room_resolve(self) -> None:
        client, put = _make_client('put', {'roomId': 'room-1'})

        result = asyncio.run(client.wave_room_resolve(['artist:12345']))

        assert result == WaveRoomReference(room_id='room-1')
        put.assert_awaited_once_with(f'{BASE}/wave/rooms/resolve', json={'seeds': ['artist:12345']})

    def test_wave_animations(self) -> None:
        client, get = _make_client('get', {'collectionAnimation': 'https://example.com/collection'})

        result = asyncio.run(client.wave_animations())

        assert isinstance(result, WaveAnimations)
        assert result.collection_animation == 'https://example.com/collection'
        get.assert_awaited_once_with(f'{BASE}/custom-wave/animations')

    def test_wave_button_personal_collection(self) -> None:
        client, get = _make_client('get', {'title': 'Тестовая кнопка', 'stationId': 'personal:collection'})

        result = asyncio.run(client.wave_button_personal_collection())

        assert isinstance(result, WaveButton)
        assert result.station_id == 'personal:collection'
        get.assert_awaited_once_with(f'{BASE}/custom-wave/wave-button/personal-collection')
