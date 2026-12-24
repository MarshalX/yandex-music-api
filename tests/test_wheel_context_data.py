from typing import Dict

from yandex_music import Client, JSONType, WheelContextData


class TestWheelContextData:
    id = 'fake-id'
    playlist_uuid = 'fake-playlist-uuid'
    seeds = ['fake-seeds']

    def test_expected_values(self, wheel_context_data: WheelContextData) -> None:
        assert wheel_context_data.id == self.id
        assert wheel_context_data.playlist_uuid == self.playlist_uuid
        assert wheel_context_data.seeds == self.seeds

    def test_de_json_none(self, client: Client) -> None:
        assert WheelContextData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WheelContextData.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'playlistUuid': self.playlist_uuid,
            'seeds': self.seeds,
        }

        result = WheelContextData.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.playlist_uuid == self.playlist_uuid
        assert result.seeds == self.seeds

    def test_equality(self) -> None:
        a = WheelContextData(id=self.id, playlist_uuid=self.playlist_uuid, seeds=self.seeds)
        b = WheelContextData(id=None, playlist_uuid=self.playlist_uuid, seeds=self.seeds)
        c = WheelContextData(id=self.id, playlist_uuid=self.playlist_uuid, seeds=self.seeds)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
