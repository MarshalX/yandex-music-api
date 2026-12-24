from typing import Dict

from yandex_music import ArtistFamiliarCollection, ArtistFamiliarWave, ArtistFamiliarYou, Client, JSONType


class TestArtistFamiliarYou:
    def test_expected_values(
        self,
        artist_familiar_you: ArtistFamiliarYou,
        artist_familiar_wave: ArtistFamiliarWave,
        artist_familiar_collection: ArtistFamiliarCollection,
    ) -> None:
        assert artist_familiar_you.wave == artist_familiar_wave
        assert artist_familiar_you.collection == artist_familiar_collection

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistFamiliarYou.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ArtistFamiliarYou.de_list([], client) == []

    def test_de_json_required(self, client: Client, artist_familiar_wave: ArtistFamiliarWave) -> None:
        json_dict: Dict[str, JSONType] = {'wave': artist_familiar_wave.to_dict()}

        result = ArtistFamiliarYou.de_json(json_dict, client)

        assert result is not None
        assert result.wave == artist_familiar_wave

    def test_de_json_all(
        self,
        client: Client,
        artist_familiar_wave: ArtistFamiliarWave,
        artist_familiar_collection: ArtistFamiliarCollection,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'wave': artist_familiar_wave.to_dict(),
            'collection': artist_familiar_collection.to_dict(),
        }

        result = ArtistFamiliarYou.de_json(json_dict, client)

        assert result is not None
        assert result.wave == artist_familiar_wave
        assert result.collection == artist_familiar_collection

    def test_equality(
        self, artist_familiar_wave: ArtistFamiliarWave, artist_familiar_collection: ArtistFamiliarCollection
    ) -> None:
        a = ArtistFamiliarYou(wave=artist_familiar_wave, collection=artist_familiar_collection)
        b = ArtistFamiliarYou(wave=None, collection=artist_familiar_collection)
        c = ArtistFamiliarYou(wave=artist_familiar_wave, collection=artist_familiar_collection)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
