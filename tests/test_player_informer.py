from typing import Dict

from yandex_music import (
    Client,
    JSONType,
    PlayerInformer,
    PlayerInformerConcert,
    PlayerInformerData,
    PlayerInformerDonation,
)


class TestPlayerInformer:
    type = 'common'

    def test_expected_values(
        self,
        player_informer: PlayerInformer,
        player_informer_concert: PlayerInformerConcert,
        player_informer_data: PlayerInformerData,
        player_informer_donation: PlayerInformerDonation,
    ) -> None:
        assert player_informer.type == self.type
        assert player_informer.informer_data == player_informer_data
        assert player_informer.concert_data == player_informer_concert
        assert player_informer.donation_data == player_informer_donation

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformer.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformer.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        player_informer_concert: PlayerInformerConcert,
        player_informer_data: PlayerInformerData,
        player_informer_donation: PlayerInformerDonation,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'informerData': player_informer_data.to_dict(),
            'concertData': player_informer_concert.to_dict(),
            'donationData': player_informer_donation.to_dict(),
        }

        result = PlayerInformer.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.informer_data == player_informer_data
        assert result.concert_data == player_informer_concert
        assert result.donation_data == player_informer_donation

    def test_equality(
        self,
        player_informer_concert: PlayerInformerConcert,
        player_informer_data: PlayerInformerData,
        player_informer_donation: PlayerInformerDonation,
    ) -> None:
        a = PlayerInformer(
            type=self.type,
            informer_data=player_informer_data,
            concert_data=player_informer_concert,
            donation_data=player_informer_donation,
        )
        b = PlayerInformer(
            type=None,
            informer_data=player_informer_data,
            concert_data=player_informer_concert,
            donation_data=player_informer_donation,
        )
        c = PlayerInformer(
            type=self.type,
            informer_data=player_informer_data,
            concert_data=player_informer_concert,
            donation_data=player_informer_donation,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
