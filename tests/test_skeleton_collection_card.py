from typing import Dict

from yandex_music import Client, Cover, JSONType, SkeletonCollectionCard


class TestSkeletonCollectionCard:
    title = 'Тестовая карточка'
    count = 42
    playlist_uuid = 'fake-playlist-uuid'
    subtitle_elements = ['Тестовый исполнитель']

    def test_expected_values(self, skeleton_collection_card: SkeletonCollectionCard, cover: Cover) -> None:
        assert skeleton_collection_card.title == self.title
        assert skeleton_collection_card.count == self.count
        assert skeleton_collection_card.playlist_uuid == self.playlist_uuid
        assert skeleton_collection_card.cover == cover
        assert skeleton_collection_card.track_covers == [cover]
        assert skeleton_collection_card.subtitle_elements == self.subtitle_elements

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonCollectionCard.de_json({}, client) is None

    def test_de_json_all(self, client: Client, cover: Cover) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'count': self.count,
            'playlistUuid': self.playlist_uuid,
            'cover': cover.to_dict(),
            'trackCovers': [cover.to_dict()],
            'subtitleElements': self.subtitle_elements,
        }

        result = SkeletonCollectionCard.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.count == self.count
        assert result.playlist_uuid == self.playlist_uuid
        assert result.cover == cover
        assert result.track_covers == [cover]
        assert result.subtitle_elements == self.subtitle_elements

    def test_equality(self) -> None:
        a = SkeletonCollectionCard(title=self.title, playlist_uuid=self.playlist_uuid)
        b = SkeletonCollectionCard(title='other', playlist_uuid=self.playlist_uuid)
        c = SkeletonCollectionCard(title=self.title, playlist_uuid=self.playlist_uuid)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
