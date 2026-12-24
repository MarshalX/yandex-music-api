from typing import Dict

from yandex_music import Client, JSONType, SimilarArtistData, SimilarArtistItem


class TestSimilarArtistItem:
    type = 'artist_item'

    def test_expected_values(
        self, similar_artist_item: SimilarArtistItem, similar_artist_data: SimilarArtistData
    ) -> None:
        assert similar_artist_item.type == self.type
        assert similar_artist_item.data == similar_artist_data

    def test_de_json_none(self, client: Client) -> None:
        assert SimilarArtistItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SimilarArtistItem.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'type': self.type}

        result = SimilarArtistItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type

    def test_de_json_all(self, client: Client, similar_artist_data: SimilarArtistData) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': similar_artist_data.to_dict(),
        }

        result = SimilarArtistItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == similar_artist_data

    def test_equality(self, similar_artist_data: SimilarArtistData) -> None:
        a = SimilarArtistItem(type=self.type, data=similar_artist_data)
        b = SimilarArtistItem(type='other', data=similar_artist_data)
        c = SimilarArtistItem(type=self.type, data=similar_artist_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
