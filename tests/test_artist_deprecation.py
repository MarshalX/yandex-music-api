from typing import Dict

from yandex_music import ArtistDeprecation, Client, JSONType


class TestArtistDeprecation:
    target_artist_id = 100500

    def test_expected_values(self, artist_deprecation: ArtistDeprecation) -> None:
        assert artist_deprecation.target_artist_id == self.target_artist_id

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistDeprecation.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'targetArtistId': self.target_artist_id}
        obj = ArtistDeprecation.de_json(json_dict, client)
        assert obj is not None

        assert obj.target_artist_id == self.target_artist_id

    def test_equality(self) -> None:
        a = ArtistDeprecation(target_artist_id=self.target_artist_id)
        b = ArtistDeprecation(target_artist_id=12345)
        c = ArtistDeprecation(target_artist_id=self.target_artist_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
