from typing import Dict

from yandex_music import (
    Album,
    Artist,
    Client,
    Cover,
    JSONType,
    PromoBanner,
    PromoBannerReporting,
    PromoImpression,
    PromoPlaybackParams,
)


class TestPromoBanner:
    cover_content_mode = 'fake-cover-content-mode'
    advertiser_artist_id = 'fake-advertiser-artist-id'

    def test_expected_values(
        self,
        promo_banner: PromoBanner,
        album: Album,
        artist: Artist,
        cover: Cover,
        promo_banner_reporting: PromoBannerReporting,
        promo_impression: PromoImpression,
        promo_playback_params: PromoPlaybackParams,
    ) -> None:
        assert promo_banner.album == album
        assert promo_banner.artists == [artist]
        assert promo_banner.cover == cover
        assert promo_banner.cover_content_mode == self.cover_content_mode
        assert promo_banner.advertiser_artist_id == self.advertiser_artist_id
        assert promo_banner.playback_params == promo_playback_params
        assert promo_banner.reporting == promo_banner_reporting
        assert promo_banner.ad_impressions == promo_impression

    def test_de_json_none(self, client: Client) -> None:
        assert PromoBanner.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoBanner.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        album: Album,
        artist: Artist,
        cover: Cover,
        promo_banner_reporting: PromoBannerReporting,
        promo_impression: PromoImpression,
        promo_playback_params: PromoPlaybackParams,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'album': album.to_dict(),
            'artists': [artist.to_dict()],
            'cover': cover.to_dict(),
            'coverContentMode': self.cover_content_mode,
            'advertiserArtistId': self.advertiser_artist_id,
            'playbackParams': promo_playback_params.to_dict(),
            'reporting': promo_banner_reporting.to_dict(),
            'adImpressions': promo_impression.to_dict(),
        }

        result = PromoBanner.de_json(json_dict, client)

        assert result is not None
        assert result.album == album
        assert result.artists == [artist]
        assert result.cover == cover
        assert result.cover_content_mode == self.cover_content_mode
        assert result.advertiser_artist_id == self.advertiser_artist_id
        assert result.playback_params == promo_playback_params
        assert result.reporting == promo_banner_reporting
        assert result.ad_impressions == promo_impression

    def test_equality(self, album: Album, artist: Artist) -> None:
        a = PromoBanner(album=album, artists=[artist])
        b = PromoBanner(album=None, artists=[artist])
        c = PromoBanner(album=album, artists=[artist])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
