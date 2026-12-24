from typing import Dict

from yandex_music import Client, JSONType, NewEpisodesEntity, Playlist, Track


class TestNewEpisodesEntity:
    type = 'playlist'

    def test_expected_values(self, new_episodes_entity: NewEpisodesEntity, playlist: Playlist, track: Track) -> None:
        assert new_episodes_entity.type == self.type
        assert new_episodes_entity.playlist == playlist
        assert new_episodes_entity.track == track

    def test_de_json_none(self, client: Client) -> None:
        assert NewEpisodesEntity.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert NewEpisodesEntity.de_list([], client) == []

    def test_de_json_all(self, client: Client, playlist: Playlist, track: Track) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'playlist': playlist.to_dict(),
            'track': track.to_dict(),
        }

        result = NewEpisodesEntity.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.playlist == playlist
        assert result.track == track

    def test_equality(self, playlist: Playlist, track: Track) -> None:
        a = NewEpisodesEntity(type=self.type, playlist=playlist, track=track)
        b = NewEpisodesEntity(type=None, playlist=playlist, track=track)
        c = NewEpisodesEntity(type=self.type, playlist=playlist, track=track)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
