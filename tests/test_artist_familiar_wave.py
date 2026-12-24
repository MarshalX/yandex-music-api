from typing import Dict

from yandex_music import ArtistFamiliarWave, Client, JSONType, Track


class TestArtistFamiliarWave:
    track_count = 7

    def test_expected_values(self, artist_familiar_wave: ArtistFamiliarWave, track: Track) -> None:
        assert artist_familiar_wave.track_count == self.track_count
        assert artist_familiar_wave.tracks == [track]

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistFamiliarWave.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ArtistFamiliarWave.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'trackCount': self.track_count}

        result = ArtistFamiliarWave.de_json(json_dict, client)

        assert result is not None
        assert result.track_count == self.track_count

    def test_de_json_all(self, client: Client, track: Track) -> None:
        json_dict: Dict[str, JSONType] = {
            'trackCount': self.track_count,
            'tracks': [track.to_dict()],
        }

        result = ArtistFamiliarWave.de_json(json_dict, client)

        assert result is not None
        assert result.track_count == self.track_count
        assert result.tracks == [track]

    def test_equality(self, track: Track) -> None:
        a = ArtistFamiliarWave(track_count=self.track_count, tracks=[track])
        b = ArtistFamiliarWave(track_count=999, tracks=[track])
        c = ArtistFamiliarWave(track_count=self.track_count, tracks=[track])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
