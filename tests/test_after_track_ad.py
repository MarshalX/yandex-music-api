from yandex_music import Ad, AfterTrackAd, Client


class TestAfterTrackAd:
    def test_expected_values(self, after_track_ad: AfterTrackAd, ad: Ad) -> None:
        assert after_track_ad.ad == ad

    def test_de_json_none(self, client: Client) -> None:
        assert AfterTrackAd.de_json({}, client) is None

    def test_de_json_all(self, client: Client, after_track_ad: AfterTrackAd, ad: Ad) -> None:
        assert AfterTrackAd.de_json({'ad': ad.to_dict()}, client) == after_track_ad

    def test_equality(self, ad: Ad) -> None:
        a = AfterTrackAd(ad)
        b = AfterTrackAd(None)
        c = AfterTrackAd(ad)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
