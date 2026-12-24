from typing import Dict

from yandex_music import Client, Cover, JSONType, PlaylistPersonalData


class TestPlaylistPersonalData:
    ever_played = True
    url_part = 'https://example.com/url_part'

    def test_expected_values(self, playlist_personal_data: PlaylistPersonalData, cover: Cover) -> None:
        assert playlist_personal_data.ever_played is self.ever_played
        assert playlist_personal_data.cover_without_text == cover
        assert playlist_personal_data.url_part == self.url_part

    def test_de_json_none(self, client: Client) -> None:
        assert PlaylistPersonalData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlaylistPersonalData.de_list([], client) == []

    def test_de_json_all(self, client: Client, cover: Cover) -> None:
        json_dict: Dict[str, JSONType] = {
            'everPlayed': self.ever_played,
            'coverWithoutText': cover.to_dict(),
            'urlPart': self.url_part,
        }

        result = PlaylistPersonalData.de_json(json_dict, client)

        assert result is not None
        assert result.ever_played is self.ever_played
        assert result.cover_without_text == cover
        assert result.url_part == self.url_part

    def test_equality(self) -> None:
        a = PlaylistPersonalData(ever_played=self.ever_played, url_part=self.url_part)
        b = PlaylistPersonalData(ever_played=None, url_part=self.url_part)
        c = PlaylistPersonalData(ever_played=self.ever_played, url_part=self.url_part)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
