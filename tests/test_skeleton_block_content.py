import asyncio
from typing import Dict, List, Optional, Tuple, Union
from unittest.mock import AsyncMock, MagicMock

import pytest

from yandex_music import (
    ArtistDonations,
    ArtistFamiliarYou,
    ArtistTracks,
    ChartInfo,
    Client,
    ClientAsync,
    CollectionWaveData,
    ContinueListen,
    DynamicPageScreen,
    FeedWizardEntryBlock,
    JSONType,
    LandingItems,
    PersonalTopArtists,
    PromoBanners,
    Q2vSuggestions,
    SkeletonArtistLink,
    SkeletonArtistPick,
    SkeletonArtistRelease,
    SkeletonBanner,
    SkeletonCollection,
    SkeletonConcertPlace,
    SkeletonConcerts,
    SkeletonContentTabs,
    SkeletonInStyle,
    SkeletonLikesAndHistory,
    SkeletonNewReleases,
    SkeletonOpenPlaylist,
    SkeletonPromotions,
    SkeletonSource,
    SkeletonSpecial,
    SkeletonUnknownBlock,
    SkeletonWaves,
    SkeletonWavesTabs,
)

BASE = 'https://api.music.yandex.net'
URI = '/landing-blocks/recently-played'

CONTENT_CASES: List[Tuple[Dict[str, JSONType], type]] = [
    ({'items': [{'type': 'album_item', 'data': {'album': {'id': 12345}}}]}, LandingItems),
    ({'items': []}, LandingItems),
    ({'items': [{'stationId': 'genre:rock', 'title': 'Рок'}]}, SkeletonWaves),
    ({'items': [{'wave': {'name': 'Рок'}, 'agent': {'animationUri': 'fake'}}]}, SkeletonWaves),
    ({'items': [{'query': 'рок'}], 'suggestionsRequestId': 'fake'}, Q2vSuggestions),
    ({'needToPassWizard': False}, FeedWizardEntryBlock),
    ({'title': 'Выбор', 'artists': [{'id': 12345}]}, FeedWizardEntryBlock),
    ({'albumBanners': []}, PromoBanners),
    ({'newReleases': [{'album': {'id': 12345}}]}, SkeletonNewReleases),
    ({'release': {'album': {'id': 12345}}, 'presaved': True}, SkeletonArtistRelease),
    ({'concerts': []}, SkeletonConcerts),
    ({'promotions': []}, SkeletonPromotions),
    ({'donations': []}, ArtistDonations),
    ({'waves': [{'id': 'fake', 'items': []}]}, SkeletonWavesTabs),
    ({'inStyleTabs': []}, SkeletonInStyle),
    ({'tabs': [{'id': 'fake', 'covers': ['fake/%%']}]}, SkeletonContentTabs),
    ({'favorites': {'count': 1}, 'history': {'title': 'История'}}, SkeletonLikesAndHistory),
    ({'likedAlbums': []}, SkeletonCollection),
    ({'likedArtists': []}, SkeletonCollection),
    ({'likedPlaylists': []}, SkeletonCollection),
    ({'createdPlaylists': []}, SkeletonCollection),
    ({'div': {'card': {'log_id': 'fake'}}}, DynamicPageScreen),
    ({'link': {'title': 'Ссылка'}}, SkeletonArtistLink),
    ({'bookshelf': {'title': 'Полка'}}, ContinueListen),
    ({'newEpisodes': {'title': 'Выпуски'}}, ContinueListen),
    ({'lastPlayed': {'type': 'album'}}, ContinueListen),
    ({'place': 'Зал', 'map': {'url': 'fake'}, 'metroStations': []}, SkeletonConcertPlace),
    ({'id': 'chart', 'type': 'chart', 'typeForFrom': 'chart', 'title': 'Чарт', 'menu': {}, 'chart': {}}, ChartInfo),
    ({'playlist': {'kind': 3}, 'artists': [{'id': 12345}]}, SkeletonArtistPick),
    ({'playlist': {'kind': 3}, 'tracks': [], 'summary': {'count': 1}}, SkeletonOpenPlaylist),
    ({'id': 'fake', 'text': 'Баннер', 'buttonText': 'Открыть'}, SkeletonBanner),
    ({'id': 'fake', 'title': 'Блок', 'lightTheme': {'textColor': '#112233'}}, SkeletonSpecial),
    ({'id': 'fake', 'title': 'Блок', 'buttonTitle': 'Открыть'}, SkeletonSpecial),
    ({'wave': {'name': 'Рок'}, 'agent': {'animationUri': 'fake'}}, CollectionWaveData),
    ({'wave': {'trackCount': 1}, 'collection': {'trackCount': 1}}, ArtistFamiliarYou),
    ({'collection': {'trackCount': 1}}, ArtistFamiliarYou),
    ({'tracks': [{'id': 12345}], 'pager': {'page': 0, 'perPage': 20, 'total': 1}}, ArtistTracks),
    ({'artists': [{'artist': {'id': 12345}, 'top': {'position': 1}}]}, PersonalTopArtists),
    ({'title': 'Топ', 'artists': [{'artist': {'id': 12345}, 'top': {'position': 1}}]}, PersonalTopArtists),
    ({'title': 'Выбор', 'playlist': {'kind': 3}, 'artists': [{'id': 12345}]}, SkeletonArtistPick),
    ({'title': 'Выбор', 'artists': []}, FeedWizardEntryBlock),
    ({'items': [], 'suggestionsRequestId': 'fake'}, Q2vSuggestions),
]

UNKNOWN_CASES: List[JSONType] = [
    {'fakeKind': [1, 2]},
    {'items': ['fake']},
    {'items': [{'fakeField': 1}]},
    {'artists': [{'artist': {'id': 12345}, 'items': []}]},
    {'title': 'Заголовок', 'artists': [{'artist': {'id': 12345}, 'items': []}]},
    {'title': 'Заголовок'},
    [{'id': 'fake-room'}],
    'fake',
]


def _make_client(result: JSONType) -> Tuple[Client, MagicMock]:
    client = Client()
    get = MagicMock(return_value=result)
    client._request = MagicMock(get=get)
    return client, get


def _make_async_client(result: JSONType) -> Tuple[ClientAsync, AsyncMock]:
    client = ClientAsync()
    get = AsyncMock(return_value=result)
    client._request = MagicMock(get=get)
    return client, get


@pytest.mark.parametrize(('data', 'expected'), CONTENT_CASES)
def test_content_model(data: Dict[str, JSONType], expected: type) -> None:
    client, get = _make_client(data)

    assert type(client.skeleton_block(URI)) is expected
    get.assert_called_once_with(f'{BASE}{URI}', {})


@pytest.mark.parametrize('data', UNKNOWN_CASES)
def test_unknown_content_keeps_data(data: JSONType) -> None:
    client, _ = _make_client(data)

    result = client.skeleton_block(URI)

    assert isinstance(result, SkeletonUnknownBlock)
    assert result.data == data


@pytest.mark.parametrize('data', [None, {}])
def test_empty_content(data: JSONType) -> None:
    client, _ = _make_client(data)

    assert client.skeleton_block(URI) is None


@pytest.mark.parametrize('source', [URI, SkeletonSource(uri=URI)])
def test_skeleton_block_async(source: Union[SkeletonSource, str]) -> None:
    client, get = _make_async_client({'items': []})

    result = asyncio.run(client.skeleton_block(source, count=3))

    assert isinstance(result, LandingItems)
    get.assert_awaited_once_with(f'{BASE}{URI}', {'count': 3})


@pytest.mark.parametrize(
    'uri',
    [
        None,
        '',
        'landing-blocks/history',
        '//example.com/block',
        'https://example.com/block',
        'http:/example.com',
        '@example.com/block',
        '.example.com/block',
        ' /landing-blocks/history',
    ],
)
def test_foreign_uri_is_rejected(uri: Optional[str]) -> None:
    client, get = _make_client({'items': []})
    client_async, get_async = _make_async_client({'items': []})

    with pytest.raises(ValueError, match='relative to the API base URL'):
        _ = client.skeleton_block(SkeletonSource(uri=uri))
    with pytest.raises(ValueError, match='relative to the API base URL'):
        _ = asyncio.run(client_async.skeleton_block(SkeletonSource(uri=uri)))

    get.assert_not_called()
    get_async.assert_not_called()


def test_fetch_block() -> None:
    client, get = _make_client({'items': []})
    source = SkeletonSource.de_json({'uri': URI, 'count': 5}, client)
    assert source is not None

    assert isinstance(source.fetch_block(), LandingItems)
    get.assert_called_once_with(f'{BASE}{URI}', {})

    assert isinstance(source.fetchBlock(count=2), LandingItems)
    get.assert_called_with(f'{BASE}{URI}', {'count': 2})


def test_fetch_block_async() -> None:
    client, get = _make_async_client({'items': []})
    source = SkeletonSource.de_json({'uri': URI}, client)
    assert source is not None

    assert isinstance(asyncio.run(source.fetch_block_async()), LandingItems)
    get.assert_awaited_once_with(f'{BASE}{URI}', {})
    assert SkeletonSource.fetchBlockAsync is SkeletonSource.fetch_block_async


def test_concerts_have_common_shape() -> None:
    client, _ = _make_client(
        {
            'concerts': [
                {'id': 'fake-1', 'city': 'Тестоград'},
                {'concert': {'id': 'fake-2'}, 'minPrice': {'value': 100, 'currency': 'RUB'}},
            ]
        }
    )

    result = client.skeleton_block(URI)

    assert isinstance(result, SkeletonConcerts)
    assert result.concerts is not None
    assert [item.concert.id for item in result.concerts if item.concert is not None] == ['fake-1', 'fake-2']
    assert result.concerts[0].min_price is None
    assert result.concerts[1].min_price is not None


def test_string_covers_become_models() -> None:
    client, _ = _make_client({'items': [{'type': 'mix', 'data': {'covers': ['fake/1', {'uri': 'fake/2'}]}}]})

    result = client.skeleton_block(URI)

    assert isinstance(result, LandingItems)
    assert result.items is not None
    data = result.items[0].data
    assert data is not None
    assert data.covers is not None
    assert [cover.uri for cover in data.covers] == ['fake/1', 'fake/2']


def test_station_item_without_data() -> None:
    client, _ = _make_client(
        {
            'items': [
                {
                    'type': 'generative_station_item',
                    'title': 'Станция',
                    'stationId': 'generative:fake',
                    'imageUrl': 'https://example.com/station',
                    'style': {'backgroundColor': '#112233', 'titleColor': '#FFEEDD'},
                }
            ]
        }
    )

    result = client.skeleton_block(URI)

    assert isinstance(result, LandingItems)
    assert result.items is not None
    item = result.items[0]
    assert (item.title, item.station_id, item.data) == ('Станция', 'generative:fake', None)
    assert item.style is not None
    assert item.style.background_color == '#112233'
