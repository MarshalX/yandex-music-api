import asyncio
from typing import Tuple
from unittest.mock import AsyncMock, MagicMock

from yandex_music import (
    AccountAbout,
    AlbumRelatedContent,
    ArtistDonations,
    ArtistFamiliarCollection,
    ArtistFamiliarYou,
    ArtistsPlayerInfo,
    ArtistsWithConcerts,
    ClientAsync,
    ConcertDetails,
    DisclaimerInfo,
    ExternalStreamingLinks,
    FamilyInviteInfo,
    PlaylistSearchTracks,
    SimilarArtistsBlock,
)

BASE = 'https://api.music.yandex.net'


def _make_client(http_method: str, result: object) -> Tuple[ClientAsync, AsyncMock]:
    send = AsyncMock(return_value=result)
    client = ClientAsync()
    client._request = MagicMock(**{http_method: send})
    return client, send


class TestAccountMethods:
    def test_account_about(self) -> None:
        client, get = _make_client('get', {'uid': 12345})

        assert asyncio.run(client.account_about()) == AccountAbout(uid=12345)
        get.assert_awaited_once_with(f'{BASE}/account/about')

    def test_account_family_invite_info(self) -> None:
        client, get = _make_client('get', {'name': 'Тест'})

        assert asyncio.run(client.account_family_invite_info('invite_1')) == FamilyInviteInfo(name='Тест')
        get.assert_awaited_once_with(f'{BASE}/account/family/invite-info/invite_1/')

    def test_account_family_accept_invite(self) -> None:
        client, post = _make_client('post', None)

        assert asyncio.run(client.account_family_accept_invite('invite_1')) is True
        post.assert_awaited_once_with(f'{BASE}/account/family/accept-invite/invite_1')


class TestAlbumMethods:
    def test_albums_related_content(self) -> None:
        client, get = _make_client('get', {'blocks': []})

        assert asyncio.run(client.albums_related_content(123)) == AlbumRelatedContent(blocks=[])
        get.assert_awaited_once_with(f'{BASE}/albums/123/related-content')

    def test_albums_external_streaming_links(self) -> None:
        client, get = _make_client('get', {'albumId': 123, 'links': []})

        result = asyncio.run(client.albums_external_streaming_links(123))

        assert result == ExternalStreamingLinks(album_id=123, links=[])
        get.assert_awaited_once_with(f'{BASE}/albums/123/external-streaming-links')

    def test_albums_donation(self) -> None:
        client, get = _make_client('get', {'donations': []})

        assert asyncio.run(client.albums_donation(123)) == ArtistDonations(donations=[])
        get.assert_awaited_once_with(f'{BASE}/donation/albums/123')


class TestArtistMethods:
    def test_artists_familiar_you(self) -> None:
        client, get = _make_client('get', {'wave': {}, 'collection': {'trackCount': 5}})

        result = asyncio.run(client.artists_familiar_you(123, wave_tracks_limit=1, collection_albums_limit=2))

        collection = ArtistFamiliarCollection(track_count=5, tracks=[], albums=[])
        assert result == ArtistFamiliarYou(collection=collection)
        get.assert_awaited_once_with(
            f'{BASE}/artists/123/familiar-you', {'waveTracksLimit': 1, 'collectionAlbumsLimit': 2}
        )

    def test_artists_familiar_you_info(self) -> None:
        client, get = _make_client('get', {'wave': {'trackCount': 1}})

        result = asyncio.run(client.artists_familiar_you_info(123, with_collection_info=False))

        assert isinstance(result, ArtistFamiliarYou)
        get.assert_awaited_once_with(
            f'{BASE}/artists/123/familiar-you/info', {'withWaveInfo': 'true', 'withCollectionInfo': 'false'}
        )

    def test_artists_similar_block(self) -> None:
        client, get = _make_client('get', {'items': []})

        assert asyncio.run(client.artists_similar_block(123)) == SimilarArtistsBlock(items=[])
        get.assert_awaited_once_with(f'{BASE}/artists/123/blocks/similar-artists')

    def test_artists_player_info(self) -> None:
        client, post = _make_client('post', {'items': []})

        assert asyncio.run(client.artists_player_info([123, '456'])) == ArtistsPlayerInfo(items=[])
        post.assert_awaited_once_with(f'{BASE}/artists/blocks/player-info', json={'artistIds': ['123', '456']})


class TestConcertMethods:
    def test_concerts_details(self) -> None:
        client, get = _make_client('get', {'title': 'Тест', 'items': []})

        result = asyncio.run(client.concerts_details('test_type', 'id_1', [1, 2]))

        assert result == ConcertDetails(title='Тест', items=[])
        get.assert_awaited_once_with(f'{BASE}/concerts/details/test_type/id_1', {'locations': '1,2'})

    def test_concerts_by_artists(self) -> None:
        client, post = _make_client('post', {'items': []})

        assert asyncio.run(client.concerts_by_artists([123], [1])) == ArtistsWithConcerts(items=[])
        post.assert_awaited_once_with(
            f'{BASE}/concerts/landing/artists', params={'locations': '1'}, json={'artistIds': ['123']}
        )


class TestDisclaimerMethods:
    def test_disclaimers(self) -> None:
        client, get = _make_client('get', [{'id': 'test_disclaimer'}])

        assert asyncio.run(client.disclaimers()) == [DisclaimerInfo(id='test_disclaimer')]
        get.assert_awaited_once_with(f'{BASE}/disclaimers')


class TestSearchPlaylistMethods:
    def test_playlist_search_tracks(self) -> None:
        client, get = _make_client('get', {'playlistTrackIds': ['101']})

        result = asyncio.run(client.playlist_search_tracks(3, 'тест', user_id=12345))

        assert result == PlaylistSearchTracks(playlist_track_ids=['101'])
        get.assert_awaited_once_with(f'{BASE}/search-playlist/12345/3', {'part': 'тест'})

    def test_playlist_search_tracks_current_user(self) -> None:
        client, get = _make_client('get', {'playlistTrackIds': ['101']})
        client.account_uid = 67890

        _ = asyncio.run(client.playlist_search_tracks(3, 'тест'))

        get.assert_awaited_once_with(f'{BASE}/search-playlist/67890/3', {'part': 'тест'})
