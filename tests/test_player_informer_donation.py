from typing import Dict

from yandex_music import ArtistDonationGoal, Client, JSONType, PlayerInformerDonation


class TestPlayerInformerDonation:
    artist_id = 19
    tip_url = 'https://example.com/tip_url'

    def test_expected_values(
        self, player_informer_donation: PlayerInformerDonation, artist_donation_goal: ArtistDonationGoal
    ) -> None:
        assert player_informer_donation.artist_id == self.artist_id
        assert player_informer_donation.tip_url == self.tip_url
        assert player_informer_donation.goal == artist_donation_goal

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformerDonation.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformerDonation.de_list([], client) == []

    def test_de_json_all(self, client: Client, artist_donation_goal: ArtistDonationGoal) -> None:
        json_dict: Dict[str, JSONType] = {
            'artistId': self.artist_id,
            'tipUrl': self.tip_url,
            'goal': artist_donation_goal.to_dict(),
        }

        result = PlayerInformerDonation.de_json(json_dict, client)

        assert result is not None
        assert result.artist_id == self.artist_id
        assert result.tip_url == self.tip_url
        assert result.goal == artist_donation_goal

    def test_equality(self) -> None:
        a = PlayerInformerDonation(artist_id=self.artist_id, tip_url=self.tip_url)
        b = PlayerInformerDonation(artist_id=None, tip_url=self.tip_url)
        c = PlayerInformerDonation(artist_id=self.artist_id, tip_url=self.tip_url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
