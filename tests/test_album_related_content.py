from typing import Dict

from yandex_music import AlbumRelatedContent, AlbumRelatedContentBlock, Client, JSONType


class TestAlbumRelatedContent:
    def test_expected_values(
        self, album_related_content: AlbumRelatedContent, album_related_content_block: AlbumRelatedContentBlock
    ) -> None:
        assert album_related_content.blocks == [album_related_content_block]

    def test_de_json_none(self, client: Client) -> None:
        assert AlbumRelatedContent.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert AlbumRelatedContent.de_list([], client) == []

    def test_de_json_required(self, client: Client, album_related_content_block: AlbumRelatedContentBlock) -> None:
        json_dict: Dict[str, JSONType] = {'blocks': [album_related_content_block.to_dict()]}

        result = AlbumRelatedContent.de_json(json_dict, client)

        assert result is not None
        assert result.blocks == [album_related_content_block]

    def test_de_json_all(self, client: Client, album_related_content_block: AlbumRelatedContentBlock) -> None:
        json_dict: Dict[str, JSONType] = {
            'blocks': [album_related_content_block.to_dict()],
        }

        result = AlbumRelatedContent.de_json(json_dict, client)

        assert result is not None
        assert result.blocks == [album_related_content_block]

    def test_equality(self, album_related_content_block: AlbumRelatedContentBlock) -> None:
        a = AlbumRelatedContent(blocks=[album_related_content_block])
        b = AlbumRelatedContent(blocks=None)
        c = AlbumRelatedContent(blocks=[album_related_content_block])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
