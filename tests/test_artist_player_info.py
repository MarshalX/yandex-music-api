from typing import Dict

from yandex_music import Artist, ArtistDonationData, ArtistPlayerInfo, Client, JSONType, Stats


class TestArtistPlayerInfo:
    description = 'Тестовое описание'

    def test_expected_values(
        self,
        artist_player_info: ArtistPlayerInfo,
        artist: Artist,
        stats: Stats,
        artist_donation_data: ArtistDonationData,
    ) -> None:
        assert artist_player_info.artist == artist
        assert artist_player_info.stats == stats
        assert artist_player_info.description == self.description
        assert artist_player_info.donation == artist_donation_data

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistPlayerInfo.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ArtistPlayerInfo.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'description': self.description}

        result = ArtistPlayerInfo.de_json(json_dict, client)

        assert result is not None
        assert result.description == self.description

    def test_de_json_all(
        self, client: Client, artist: Artist, stats: Stats, artist_donation_data: ArtistDonationData
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'artist': artist.to_dict(),
            'stats': stats.to_dict(),
            'description': self.description,
            'donation': artist_donation_data.to_dict(),
        }

        result = ArtistPlayerInfo.de_json(json_dict, client)

        assert result is not None
        assert result.artist == artist
        assert result.stats == stats
        assert result.description == self.description
        assert result.donation == artist_donation_data

    def test_equality(self, artist: Artist) -> None:
        a = ArtistPlayerInfo(artist=artist)
        b = ArtistPlayerInfo(artist=None)
        c = ArtistPlayerInfo(artist=artist)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
