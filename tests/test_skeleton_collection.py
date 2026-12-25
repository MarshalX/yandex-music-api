from typing import Dict

from yandex_music import Client, JSONType, LandingItem, SkeletonCollection


class TestSkeletonCollection:
    def test_expected_values(self, skeleton_collection: SkeletonCollection, landing_item: LandingItem) -> None:
        assert skeleton_collection.liked_albums == [landing_item]
        assert skeleton_collection.liked_artists == [landing_item]
        assert skeleton_collection.liked_playlists == [landing_item]
        assert skeleton_collection.created_playlists == [landing_item]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonCollection.de_json({}, client) is None

    def test_de_json_all(self, client: Client, landing_item: LandingItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'likedAlbums': [landing_item.to_dict()],
            'likedArtists': [landing_item.to_dict()],
            'likedPlaylists': [landing_item.to_dict()],
            'createdPlaylists': [landing_item.to_dict()],
        }

        result = SkeletonCollection.de_json(json_dict, client)

        assert result is not None
        assert result.liked_albums == [landing_item]
        assert result.liked_artists == [landing_item]
        assert result.liked_playlists == [landing_item]
        assert result.created_playlists == [landing_item]

    def test_equality(self, landing_item: LandingItem) -> None:
        a = SkeletonCollection(
            liked_albums=[landing_item],
            liked_artists=[landing_item],
            liked_playlists=[landing_item],
            created_playlists=[landing_item],
        )
        b = SkeletonCollection(
            liked_albums=[],
            liked_artists=[landing_item],
            liked_playlists=[landing_item],
            created_playlists=[landing_item],
        )
        c = SkeletonCollection(
            liked_albums=[landing_item],
            liked_artists=[landing_item],
            liked_playlists=[landing_item],
            created_playlists=[landing_item],
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
