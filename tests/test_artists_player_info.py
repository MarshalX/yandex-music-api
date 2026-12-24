from typing import Dict

from yandex_music import ArtistPlayerInfo, ArtistsPlayerInfo, Client, JSONType


class TestArtistsPlayerInfo:
    def test_expected_values(
        self, artists_player_info: ArtistsPlayerInfo, artist_player_info: ArtistPlayerInfo
    ) -> None:
        assert artists_player_info.items == [artist_player_info]

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistsPlayerInfo.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ArtistsPlayerInfo.de_list([], client) == []

    def test_de_json_required(self, client: Client, artist_player_info: ArtistPlayerInfo) -> None:
        json_dict: Dict[str, JSONType] = {'items': [artist_player_info.to_dict()]}

        result = ArtistsPlayerInfo.de_json(json_dict, client)

        assert result is not None
        assert result.items == [artist_player_info]

    def test_de_json_all(self, client: Client, artist_player_info: ArtistPlayerInfo) -> None:
        json_dict: Dict[str, JSONType] = {
            'items': [artist_player_info.to_dict()],
        }

        result = ArtistsPlayerInfo.de_json(json_dict, client)

        assert result is not None
        assert result.items == [artist_player_info]

    def test_equality(self, artist_player_info: ArtistPlayerInfo) -> None:
        a = ArtistsPlayerInfo(items=[artist_player_info])
        b = ArtistsPlayerInfo(items=None)
        c = ArtistsPlayerInfo(items=[artist_player_info])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
