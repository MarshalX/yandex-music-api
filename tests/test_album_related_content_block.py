from typing import Dict

from yandex_music import Album, AlbumRelatedContentBlock, Client, JSONType


class TestAlbumRelatedContentBlock:
    id = 'block_1'
    type = 'authors-books'
    title = 'Другие книги автора'
    author_ids = [101, 102]
    category_id = 'category_1'

    def test_expected_values(self, album_related_content_block: AlbumRelatedContentBlock, album: Album) -> None:
        assert album_related_content_block.id == self.id
        assert album_related_content_block.type == self.type
        assert album_related_content_block.title == self.title
        assert album_related_content_block.albums == [album]
        assert album_related_content_block.author_ids == self.author_ids
        assert album_related_content_block.category_id == self.category_id

    def test_de_json_none(self, client: Client) -> None:
        assert AlbumRelatedContentBlock.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert AlbumRelatedContentBlock.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'id': self.id}

        result = AlbumRelatedContentBlock.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id

    def test_de_json_all(self, client: Client, album: Album) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'type': self.type,
            'title': self.title,
            'albums': [album.to_dict()],
            'authorIds': list(self.author_ids),
            'categoryId': self.category_id,
        }

        result = AlbumRelatedContentBlock.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.type == self.type
        assert result.title == self.title
        assert result.albums == [album]
        assert result.author_ids == self.author_ids
        assert result.category_id == self.category_id

    def test_equality(self) -> None:
        a = AlbumRelatedContentBlock(id=self.id, type=self.type)
        b = AlbumRelatedContentBlock(id='other', type=self.type)
        c = AlbumRelatedContentBlock(id=self.id, type=self.type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
