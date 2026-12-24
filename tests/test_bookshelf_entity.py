from typing import Dict

from yandex_music import Album, BookshelfEntity, Client, JSONType, Track


class TestBookshelfEntity:
    type = 'album'
    listening_date = '2020-01-01T00:00:00+00:00'

    def test_expected_values(self, bookshelf_entity: BookshelfEntity, album: Album, track: Track) -> None:
        assert bookshelf_entity.type == self.type
        assert bookshelf_entity.album == album
        assert bookshelf_entity.track == track
        assert bookshelf_entity.listening_date == self.listening_date

    def test_de_json_none(self, client: Client) -> None:
        assert BookshelfEntity.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert BookshelfEntity.de_list([], client) == []

    def test_de_json_all(self, client: Client, album: Album, track: Track) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'album': album.to_dict(),
            'track': track.to_dict(),
            'listeningDate': self.listening_date,
        }

        result = BookshelfEntity.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.album == album
        assert result.track == track
        assert result.listening_date == self.listening_date

    def test_equality(self, album: Album, track: Track) -> None:
        a = BookshelfEntity(type=self.type, album=album, track=track)
        b = BookshelfEntity(type=None, album=album, track=track)
        c = BookshelfEntity(type=self.type, album=album, track=track)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
