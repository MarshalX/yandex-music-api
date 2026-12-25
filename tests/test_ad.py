from typing import Dict

import pytest

from yandex_music import Ad, AfterTrackAdParams, Client, JSONType


class TestAd:
    after_play = 'ad'
    after_skip = 'none'

    def test_expected_values(self, ad: Ad, after_track_ad_params: AfterTrackAdParams) -> None:
        assert ad.after_play == self.after_play
        assert ad.after_skip == self.after_skip
        assert ad.ads_params == after_track_ad_params

    def test_de_json_none(self, client: Client) -> None:
        assert Ad.de_json({}, client) is None

    def test_de_json_all(self, client: Client, ad: Ad, after_track_ad_params: AfterTrackAdParams) -> None:
        json_dict: Dict[str, JSONType] = {
            'afterPlay': self.after_play,
            'afterSkip': self.after_skip,
            'adsParams': after_track_ad_params.to_dict(),
        }

        assert Ad.de_json(json_dict, client) == ad

    @pytest.mark.parametrize(
        ('after_play', 'after_skip', 'played_share', 'expected'),
        [
            ('ad', 'none', 1.0, True),
            ('ad', 'none', 0.5, True),
            ('ad', 'none', 0.49, False),
            ('none', 'ad', 0.1, True),
            ('none', 'ad', 0.9, False),
            ('jingle', 'jingle', 1.0, False),
            (None, None, 1.0, False),
        ],
    )
    def test_is_required(self, after_play: str, after_skip: str, played_share: float, expected: bool) -> None:
        assert Ad(after_play, after_skip).is_required(played_share) is expected

    def test_equality(self) -> None:
        a = Ad(after_play=self.after_play)
        b = Ad(after_play='none')
        c = Ad(after_play=self.after_play)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
