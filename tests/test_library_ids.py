from typing import Dict

from yandex_music import Client, JSONType, LibraryIds


class TestLibraryIds:
    default_library = {'12345': 1, '12346': -1}
    library = {'12347': 1}
    artists = {'41': 1}
    albums = {'678': 1}
    playlists = {'100500:3': 1}
    users = {'100501': 1}
    genres = {'rock': 1}
    labels = {'99': 1}

    def test_expected_values(self, library_ids: LibraryIds) -> None:
        assert library_ids.default_library == self.default_library
        assert library_ids.library == self.library
        assert library_ids.artists == self.artists
        assert library_ids.albums == self.albums
        assert library_ids.playlists == self.playlists
        assert library_ids.users == self.users
        assert library_ids.genres == self.genres
        assert library_ids.labels == self.labels

    def test_de_json_none(self, client: Client) -> None:
        assert LibraryIds.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LibraryIds.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'defaultLibrary': {**self.default_library},
            'library': {**self.library},
            'artists': {**self.artists},
            'albums': {**self.albums},
            'playlists': {**self.playlists},
            'users': {**self.users},
            'genres': {**self.genres},
            'labels': {**self.labels},
        }

        result = LibraryIds.de_json(json_dict, client)

        assert result is not None
        assert result.default_library == self.default_library
        assert result.library == self.library
        assert result.artists == self.artists
        assert result.albums == self.albums
        assert result.playlists == self.playlists
        assert result.users == self.users
        assert result.genres == self.genres
        assert result.labels == self.labels

    def test_equality(self) -> None:
        a = LibraryIds(
            default_library=self.default_library,
            library=self.library,
            artists=self.artists,
            albums=self.albums,
            playlists=self.playlists,
            users=self.users,
            genres=self.genres,
            labels=self.labels,
        )
        b = LibraryIds(
            default_library={},
            library=self.library,
            artists=self.artists,
            albums=self.albums,
            playlists=self.playlists,
            users=self.users,
            genres=self.genres,
            labels=self.labels,
        )
        c = LibraryIds(
            default_library=self.default_library,
            library=self.library,
            artists=self.artists,
            albums=self.albums,
            playlists=self.playlists,
            users=self.users,
            genres=self.genres,
            labels=self.labels,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
