import asyncio
from typing import Awaitable, Callable, Dict, List, Tuple
from unittest.mock import AsyncMock, MagicMock

import pytest

from yandex_music import (
    AlbumChart,
    Bookshelf,
    BookshelfOverview,
    Catalogue,
    CategoryAlbums,
    ClientAsync,
    ContinueListen,
    EditorialAlbums,
    EditorialPlaylists,
    FeedPromotion,
    FeedWizardArtists,
    FeedWizardEntryBlock,
    FeedWizardGenres,
    InfiniteFeed,
    LandingItems,
    NewEpisodes,
    NonMusicAbout,
    NonMusicEpisodeAbout,
    PersonalTopArtists,
    PlayerInformers,
    PlayerInformerTrack,
    PromoAlbum,
    PromoBanners,
    PromoCards,
    PromotionPreview,
    RecapSlides,
    Skeleton,
    SpecialHeader,
    TopByGenre,
    TrackFilter,
    TrackFilters,
    TrackWordsCards,
    Wheel,
    WheelContext,
    WheelContextData,
    WheelFeedback,
    WheelFeedbackItem,
    WordsBigCard,
    WordsBigCardContext,
    WordsCardFeedback,
    WordsViewedBigCard,
)

BASE = 'https://api.music.yandex.net'

Call = Callable[[ClientAsync], Awaitable[object]]


GET_CASES: List[Tuple[Call, str, type]] = [
    (lambda c: c.non_music_catalogue(), '/non-music/catalogue', Catalogue),
    (lambda c: c.non_music_category('fake'), '/non-music/category/fake', Catalogue),
    (lambda c: c.non_music_category_albums('fake'), '/non-music/category/fake/albums', CategoryAlbums),
    (lambda c: c.non_music_editorial_albums('fake'), '/non-music/editorial/album/fake', EditorialAlbums),
    (lambda c: c.non_music_editorial_playlists('fake'), '/non-music/editorial/playlist/fake', EditorialPlaylists),
    (lambda c: c.non_music_new_episodes(), '/non-music/new-episodes', NewEpisodes),
    (lambda c: c.podcasts_chart(), '/chart/podcasts', AlbumChart),
    (lambda c: c.podcasts_chart_category('fake'), '/chart/podcasts/category/fake', AlbumChart),
    (lambda c: c.children_landing_catalogue(), '/children-landing/catalogue', Catalogue),
    (lambda c: c.children_landing_category('fake'), '/children-landing/category/fake', Catalogue),
    (
        lambda c: c.children_landing_editorial_albums('fake'),
        '/children-landing/editorial/album/fake',
        EditorialAlbums,
    ),
    (
        lambda c: c.children_landing_editorial_playlists('fake'),
        '/children-landing/editorial/playlist/fake',
        EditorialPlaylists,
    ),
    (lambda c: c.track_filter('fake'), '/filters/fake', TrackFilter),
    (lambda c: c.landing_special_header(), '/landing/special-header', SpecialHeader),
    (lambda c: c.feed_wizard_genres(), '/feed/wizard2-new/get-genres', FeedWizardGenres),
    (lambda c: c.personal_top_artists(), '/personal/top/artists/month', PersonalTopArtists),
    (lambda c: c.recap_user(), '/recap-slides/user', RecapSlides),
    (lambda c: c.recap_kids(), '/recap-slides/kids', RecapSlides),
    (lambda c: c.recap_artist(12345), '/recap-slides/artist/12345', RecapSlides),
    (lambda c: c.recap_podcast(12345), '/recap-slides/podcast/12345', RecapSlides),
    (lambda c: c.recap_special('fake'), '/recap-slides/special/fake', RecapSlides),
    (lambda c: c.non_music_bookshelf(), '/non-music/bookshelf', BookshelfOverview),
    (lambda c: c.non_music_compilation('fake'), '/non-music/compilations/fake', EditorialAlbums),
    (lambda c: c.non_music_book_about(12345), '/non-music/blocks/books/12345/about', NonMusicAbout),
    (lambda c: c.non_music_podcast_about(12345), '/non-music/blocks/podcasts/12345/about', NonMusicAbout),
    (
        lambda c: c.non_music_episode_about(12345),
        '/non-music/blocks/podcasts/episodes/12345/about',
        NonMusicEpisodeAbout,
    ),
    (lambda c: c.albums_chart(), '/chart/albums', AlbumChart),
    (lambda c: c.children_landing_category_albums('fake'), '/children-landing/category/fake/albums', CategoryAlbums),
    (lambda c: c.children_landing_compilation('fake'), '/children-landing/compilations/fake', EditorialAlbums),
    (lambda c: c.promo_cards('fake'), '/rewind/cards/promo/fake', PromoCards),
]

GET_PARAMS_CASES: List[Tuple[Call, str, Dict[str, object], type]] = [
    (lambda c: c.non_music_liked(), '/non-music/bookshelf/liked', {'page': 0, 'pageSize': 20}, Bookshelf),
    (
        lambda c: c.non_music_recently_played(1, 5),
        '/non-music/bookshelf/recently-played',
        {'page': 1, 'pageSize': 5},
        Bookshelf,
    ),
    (
        lambda c: c.kids_liked_albums(),
        '/landing-blocks/collection/kids/albums-liked',
        {'page': 0, 'pageSize': 20},
        LandingItems,
    ),
    (
        lambda c: c.kids_liked_playlists(),
        '/landing-blocks/collection/kids/playlists-liked',
        {'page': 0, 'pageSize': 20},
        LandingItems,
    ),
    (
        lambda c: c.kids_liked_tracks(),
        '/landing-blocks/collection/kids/tracks-liked',
        {'page': 0, 'pageSize': 20},
        LandingItems,
    ),
    (
        lambda c: c.landing_block_entities('fake'),
        '/landing/block/fake/entities',
        {'page': 0, 'pageSize': 20},
        LandingItems,
    ),
    (lambda c: c.landing_skeleton(), '/landing/skeleton/main', {}, Skeleton),
    (
        lambda c: c.landing_skeleton('kids', show_wizard=True, locations='fake'),
        '/landing/skeleton/kids',
        {'showWizard': 'true', 'locations': 'fake'},
        Skeleton,
    ),
    (
        lambda c: c.infinite_feed(2, 'fake'),
        '/infinite-feed',
        {'batchNumber': 2, 'landingType': 'fake', 'supportedBlocks': 'generic'},
        InfiniteFeed,
    ),
    (
        lambda c: c.top_by_genre('artists', 'pop', popular_tracks_per_artist=1, chart_region='russia'),
        '/top/artists',
        {
            'genre': 'pop',
            'period': 'week',
            'page': 0,
            'pageSize': 20,
            'popularTracksPerArtist': 1,
            'chartRegion': 'russia',
        },
        TopByGenre,
    ),
    (
        lambda c: c.feed_promotion('fake', check_content=False),
        '/feed/promotions/fake',
        {'checkContent': 'false'},
        FeedPromotion,
    ),
    (lambda c: c.promo_album(12345, 'fake'), '/promo/albums/12345', {'campaignId': 'fake'}, PromoAlbum),
    (
        lambda c: c.non_music_continue_listen(),
        '/landing-blocks/non-music/continue-listen',
        {'type': 'ALL'},
        ContinueListen,
    ),
    (
        lambda c: c.landing_tag_block_entities('tag', 'meta_tag_new_albums'),
        '/landing-blocks/entities/tag/tag/block/meta_tag_new_albums',
        {'page': 0, 'page-size': 20},
        LandingItems,
    ),
    (lambda c: c.landing_promo_preview('fake'), '/landing/promo/preview', {'promoId': 'fake'}, PromotionPreview),
    (
        lambda c: c.feed_wizard_entry_block([1, 2]),
        '/feed/wizard/entry-block',
        {'artist-ids': '1,2'},
        FeedWizardEntryBlock,
    ),
    (
        lambda c: c.promo_block_banners(deduplicate_new_releases=True, imp_id='fake'),
        '/promo/block/banners',
        {'deduplicateNewReleases': 'true', 'impId': 'fake'},
        PromoBanners,
    ),
]

POST_CASES: List[Tuple[Call, str, Dict[str, object], type]] = [
    (lambda c: c.track_filters(['1', '2']), '/filters/tracks', {'trackIds': ['1', '2']}, TrackFilters),
    (
        lambda c: c.feed_wizard_artists('pop', 5, liked_artists=[1]),
        '/feed/wizard2-new/get-artists-by-genre',
        {'genre': 'pop', 'countOfNewArtists': 5, 'showedArtists': [], 'likedArtists': [1], 'unlikedArtists': []},
        FeedWizardArtists,
    ),
    (
        lambda c: c.wheel(),
        '/wheel/new',
        {'context': {'type': 'EMPTY'}, 'feedbacks': []},
        Wheel,
    ),
]


def _make_client(http_method: str, result: object) -> Tuple[ClientAsync, AsyncMock]:
    send = AsyncMock(return_value=result)
    client = ClientAsync()
    client._request = MagicMock(**{http_method: send})
    return client, send


async def _run(call: Call, client: ClientAsync) -> object:
    return await call(client)


@pytest.mark.parametrize(('call', 'path', 'model'), GET_CASES)
def test_get(call: Call, path: str, model: type) -> None:
    client, get = _make_client('get', {'title': 'Тестовый заголовок'})

    result = asyncio.run(_run(call, client))

    assert isinstance(result, model)
    get.assert_awaited_once_with(f'{BASE}{path}')


@pytest.mark.parametrize(('call', 'path', 'params', 'model'), GET_PARAMS_CASES)
def test_get_with_params(call: Call, path: str, params: Dict[str, object], model: type) -> None:
    client, get = _make_client('get', {'title': 'Тестовый заголовок'})

    result = asyncio.run(_run(call, client))

    assert isinstance(result, model)
    get.assert_awaited_once_with(f'{BASE}{path}', params)


@pytest.mark.parametrize(('call', 'path', 'body', 'model'), POST_CASES)
def test_post(call: Call, path: str, body: Dict[str, object], model: type) -> None:
    client, post = _make_client('post', {'title': 'Тестовый заголовок'})

    result = asyncio.run(_run(call, client))

    assert isinstance(result, model)
    post.assert_awaited_once_with(f'{BASE}{path}', json=body)


def test_wheel_with_feedback() -> None:
    client, post = _make_client('post', {'wheelId': 'fake-wheel-id'})
    context = WheelContext('PLAYLIST', WheelContextData(playlist_uuid='fake-uuid'))
    feedback = WheelFeedback('fake-wheel-id', 1000, 'CLICK', WheelFeedbackItem('WAVE', 'fake-id'), 1)

    result = asyncio.run(client.wheel(context, [feedback]))

    assert result is not None
    post.assert_awaited_once_with(
        f'{BASE}/wheel/new',
        json={
            'context': {'type': 'PLAYLIST', 'data': {'playlistUuid': 'fake-uuid'}},
            'feedbacks': [
                {
                    'wheelId': 'fake-wheel-id',
                    'timestamp': 1000,
                    'eventType': 'CLICK',
                    'item': {'type': 'WAVE', 'id': 'fake-id'},
                    'position': 1,
                }
            ],
        },
    )


def test_feed_wizard_finish() -> None:
    client, post = _make_client('post', None)

    assert asyncio.run(client.feed_wizard_finish('pop', [1], [2])) is True
    post.assert_awaited_once_with(
        f'{BASE}/feed/wizard2-new/finish', json={'genre': 'pop', 'likedArtists': [1], 'unlikedArtists': [2]}
    )


def test_promo_feedback() -> None:
    client, post = _make_client('post', None)

    assert asyncio.run(client.promo_feedback('like', campaign_id='fake')) is True
    post.assert_awaited_once_with(f'{BASE}/promo/feedback', json={'reaction': 'like', 'campaignId': 'fake'})


def test_words_cards() -> None:
    client, post = _make_client('post', [{'id': '12345', 'cards': []}])

    result = asyncio.run(
        client.words_cards(
            ['12345'],
            viewed_cards=['fake-card'],
            viewed_big_cards=[WordsViewedBigCard('fake-card', ['fake-big-card'])],
            action_provider='lumen',
            seeds=['user:onyourwave'],
            locations='fake',
        )
    )

    assert result == [TrackWordsCards(id='12345', cards=[])]
    post.assert_awaited_once_with(
        f'{BASE}/words/cards',
        params={'locations': 'fake'},
        json={
            'trackIds': ['12345'],
            'viewedCards': ['fake-card'],
            'viewedBigCards': [{'cardId': 'fake-card', 'bigCardIds': ['fake-big-card']}],
            'actionProvider': 'lumen',
            'waveContext': {'seeds': ['user:onyourwave']},
        },
    )


def test_words_cards_feedback() -> None:
    client, put = _make_client('put', None)

    assert asyncio.run(client.words_cards_feedback([WordsCardFeedback('fake-card', feedback_state='like')])) is True
    put.assert_awaited_once_with(
        f'{BASE}/words/cards/feedback',
        json={'feedback': [{'id': 'fake-card', 'feedbackState': 'like'}]},
    )


def test_special_header_empty() -> None:
    client, _ = _make_client('get', {})

    assert asyncio.run(client.landing_special_header()) is None


def test_feed_playlist_seen() -> None:
    client, get = _make_client('get', None)

    assert asyncio.run(client.feed_playlist_seen('fake')) is True
    get.assert_awaited_once_with(f'{BASE}/feed/playlists/seen', {'playlistId': 'fake'})


def test_wheel_feedbacks() -> None:
    client, post = _make_client('post', None)
    feedback = WheelFeedback('fake-wheel-id', 1000, 'VIEW', WheelFeedbackItem('WAVE', 'fake-id'), 1)

    assert asyncio.run(client.wheel_feedbacks([feedback])) is True
    post.assert_awaited_once_with(
        f'{BASE}/wheel/feedbacks',
        json={
            'feedbacks': [
                {
                    'wheelId': 'fake-wheel-id',
                    'timestamp': 1000,
                    'eventType': 'VIEW',
                    'item': {'type': 'WAVE', 'id': 'fake-id'},
                    'position': 1,
                }
            ]
        },
        allow_empty=True,
    )


def test_words_big_cards() -> None:
    client, post = _make_client('post', [{'id': 'fake-big-card', 'text': 'Тестовый текст'}])
    context = WordsBigCardContext('fake-big-card', '12345', 'fake-card')

    result = asyncio.run(client.words_big_cards(['fake-big-card'], [context], 'alice'))

    assert result == [WordsBigCard('fake-big-card', 'Тестовый текст')]
    post.assert_awaited_once_with(
        f'{BASE}/words/big-cards',
        json={
            'bigCardIds': ['fake-big-card'],
            'bigCardContexts': [{'bigCardId': 'fake-big-card', 'trackId': '12345', 'cardId': 'fake-card'}],
            'actionProvider': 'alice',
        },
    )


def test_player_informers() -> None:
    client, post = _make_client('post', {'informers': []})

    result = asyncio.run(client.player_informers([PlayerInformerTrack('12345', ['1'], '2')], 'fake'))

    assert isinstance(result, PlayerInformers)
    post.assert_awaited_once_with(
        f'{BASE}/player-informers',
        params={'locations': 'fake'},
        json={'tracks': [{'trackId': '12345', 'artistIds': ['1'], 'albumId': '2'}]},
    )


def test_wheel_partial_feedback() -> None:
    client, post = _make_client('post', None)

    assert asyncio.run(client.wheel_feedbacks([WheelFeedback('fake-wheel-id', item=WheelFeedbackItem('WAVE'))])) is True
    post.assert_awaited_once_with(
        f'{BASE}/wheel/feedbacks',
        json={'feedbacks': [{'wheelId': 'fake-wheel-id', 'item': {'type': 'WAVE'}}]},
        allow_empty=True,
    )
