from typing import Dict

from yandex_music import Client, JSONType, SimilarEntityItem, TrackSimilarEntities


class TestTrackSimilarEntities:
    def test_expected_values(
        self, track_similar_entities: TrackSimilarEntities, similar_entity_item: SimilarEntityItem
    ) -> None:
        assert track_similar_entities.items == [similar_entity_item]

    def test_de_json_none(self, client: Client) -> None:
        assert TrackSimilarEntities.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackSimilarEntities.de_list([], client) == []

    def test_de_json_all(self, client: Client, similar_entity_item: SimilarEntityItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'items': [similar_entity_item.to_dict()],
        }

        result = TrackSimilarEntities.de_json(json_dict, client)

        assert result is not None
        assert result.items == [similar_entity_item]

    def test_equality(self, similar_entity_item: SimilarEntityItem) -> None:
        a = TrackSimilarEntities(items=[similar_entity_item])
        b = TrackSimilarEntities(items=[])
        c = TrackSimilarEntities(items=[similar_entity_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
