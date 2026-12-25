"""Содержимое блока скелетона."""

from typing import TYPE_CHECKING, Callable, Dict, Optional, Tuple, Union

from yandex_music import (
    ArtistDonations,
    ArtistFamiliarYou,
    ArtistTracks,
    ChartInfo,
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
    SkeletonSpecial,
    SkeletonUnknownBlock,
    SkeletonWaves,
    SkeletonWavesTabs,
)
from yandex_music.utils.normalize import _normalize_key

if TYPE_CHECKING:
    from yandex_music import ClientType

SkeletonBlockContent = Union[
    ArtistDonations,
    ArtistFamiliarYou,
    ArtistTracks,
    ChartInfo,
    CollectionWaveData,
    ContinueListen,
    DynamicPageScreen,
    FeedWizardEntryBlock,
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
    SkeletonSpecial,
    SkeletonUnknownBlock,
    SkeletonWaves,
    SkeletonWavesTabs,
]

_DeJson = Callable[[JSONType, 'ClientType'], Optional[SkeletonBlockContent]]

_KEYS_TO_DE_JSON: Tuple[Tuple[Tuple[str, ...], _DeJson], ...] = (
    (('suggestions_request_id',), Q2vSuggestions.de_json),
    (('need_to_pass_wizard',), FeedWizardEntryBlock.de_json),
    (('album_banners',), PromoBanners.de_json),
    (('new_releases',), SkeletonNewReleases.de_json),
    (('release',), SkeletonArtistRelease.de_json),
    (('concerts',), SkeletonConcerts.de_json),
    (('promotions',), SkeletonPromotions.de_json),
    (('donations',), ArtistDonations.de_json),
    (('waves',), SkeletonWavesTabs.de_json),
    (('in_style_tabs',), SkeletonInStyle.de_json),
    (('tabs',), SkeletonContentTabs.de_json),
    (('favorites',), SkeletonLikesAndHistory.de_json),
    (('liked_albums',), SkeletonCollection.de_json),
    (('liked_artists',), SkeletonCollection.de_json),
    (('liked_playlists',), SkeletonCollection.de_json),
    (('created_playlists',), SkeletonCollection.de_json),
    (('div',), DynamicPageScreen.de_json),
    (('link',), SkeletonArtistLink.de_json),
    (('bookshelf',), ContinueListen.de_json),
    (('new_episodes',), ContinueListen.de_json),
    (('last_played',), ContinueListen.de_json),
    (('place', 'map'), SkeletonConcertPlace.de_json),
    (('chart', 'menu'), ChartInfo.de_json),
    (('playlist', 'artists'), SkeletonArtistPick.de_json),
    (('playlist', 'tracks'), SkeletonOpenPlaylist.de_json),
    (('button_text',), SkeletonBanner.de_json),
    (('light_theme',), SkeletonSpecial.de_json),
    (('button_title',), SkeletonSpecial.de_json),
    (('wave', 'agent'), CollectionWaveData.de_json),
    (('wave',), ArtistFamiliarYou.de_json),
    (('collection',), ArtistFamiliarYou.de_json),
    (('tracks',), ArtistTracks.de_json),
)

_FALLBACK_KEYS_TO_DE_JSON: Tuple[Tuple[Tuple[str, ...], _DeJson], ...] = (
    (('title', 'artists'), FeedWizardEntryBlock.de_json),
)

_ITEM_KEYS_TO_DE_JSON: Tuple[Tuple[str, str, _DeJson], ...] = (
    ('items', 'type', LandingItems.de_json),
    ('items', 'station_id', SkeletonWaves.de_json),
    ('items', 'wave', SkeletonWaves.de_json),
    ('artists', 'top', PersonalTopArtists.de_json),
    ('artists', 'artist', SkeletonUnknownBlock.de_json),
)


def _normalize_keys(data: Dict[str, JSONType]) -> Dict[str, JSONType]:
    return {_normalize_key(key): value for key, value in data.items()}


def _find_by_keys(
    block: Dict[str, JSONType], keys_to_de_json: Tuple[Tuple[Tuple[str, ...], _DeJson], ...]
) -> Optional[_DeJson]:
    for keys, de_json in keys_to_de_json:
        if all(key in block for key in keys):
            return de_json

    return None


def _find_by_items(block: Dict[str, JSONType]) -> Optional[_DeJson]:
    for list_key, item_key, de_json in _ITEM_KEYS_TO_DE_JSON:
        items = block.get(list_key)
        if not isinstance(items, list) or len(items) == 0:
            continue

        first = items[0]
        if isinstance(first, dict) and item_key in _normalize_keys(first):
            return de_json

    if block.get('items') == []:
        return LandingItems.de_json

    return None


def _find_de_json(data: JSONType) -> _DeJson:
    if not isinstance(data, dict):
        return SkeletonUnknownBlock.de_json

    block = _normalize_keys(data)
    candidates = (
        _find_by_keys(block, _KEYS_TO_DE_JSON),
        _find_by_items(block),
        _find_by_keys(block, _FALLBACK_KEYS_TO_DE_JSON),
    )

    return next((de_json for de_json in candidates if de_json is not None), SkeletonUnknownBlock.de_json)


def de_block_content(data: JSONType, client: 'ClientType') -> Optional[SkeletonBlockContent]:
    """Десериализация содержимого блока скелетона.

    Note:
        Вид блока в ответе не указан, поэтому модель выбирается по набору полей.
        Для неизвестного вида возвращается :obj:`yandex_music.SkeletonUnknownBlock` с исходными данными.

        Если список `items` пуст и других признаков вида нет, возвращается :obj:`yandex_music.LandingItems`.

    Args:
        data (:obj:`JSONType`): Содержимое блока.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.

    Returns:
        :obj:`yandex_music.SkeletonBlockContent` | :obj:`None`: Содержимое блока или :obj:`None`, если блок пуст.
    """
    return _find_de_json(data)(data, client)
