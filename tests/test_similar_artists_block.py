from typing import Dict

from yandex_music import Client, JSONType, SimilarArtistItem, SimilarArtistsBlock


class TestSimilarArtistsBlock:
    def test_expected_values(
        self, similar_artists_block: SimilarArtistsBlock, similar_artist_item: SimilarArtistItem
    ) -> None:
        assert similar_artists_block.items == [similar_artist_item]

    def test_de_json_none(self, client: Client) -> None:
        assert SimilarArtistsBlock.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SimilarArtistsBlock.de_list([], client) == []

    def test_de_json_required(self, client: Client, similar_artist_item: SimilarArtistItem) -> None:
        json_dict: Dict[str, JSONType] = {'items': [similar_artist_item.to_dict()]}

        result = SimilarArtistsBlock.de_json(json_dict, client)

        assert result is not None
        assert result.items == [similar_artist_item]

    def test_de_json_all(self, client: Client, similar_artist_item: SimilarArtistItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'items': [similar_artist_item.to_dict()],
        }

        result = SimilarArtistsBlock.de_json(json_dict, client)

        assert result is not None
        assert result.items == [similar_artist_item]

    def test_equality(self, similar_artist_item: SimilarArtistItem) -> None:
        a = SimilarArtistsBlock(items=[similar_artist_item])
        b = SimilarArtistsBlock(items=None)
        c = SimilarArtistsBlock(items=[similar_artist_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
