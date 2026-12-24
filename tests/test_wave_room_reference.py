from typing import Dict

from yandex_music import Client, JSONType, WaveRoomReference


class TestWaveRoomReference:
    room_id = 'fake-room-id'

    def test_expected_values(self, wave_room_reference: WaveRoomReference) -> None:
        assert wave_room_reference.room_id == self.room_id

    def test_de_json_none(self, client: Client) -> None:
        assert WaveRoomReference.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveRoomReference.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'roomId': self.room_id,
        }

        result = WaveRoomReference.de_json(json_dict, client)

        assert result is not None
        assert result.room_id == self.room_id

    def test_equality(self) -> None:
        a = WaveRoomReference(room_id=self.room_id)
        b = WaveRoomReference(room_id='other')
        c = WaveRoomReference(room_id=self.room_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
