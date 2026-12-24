from typing import Dict

from yandex_music import Client, JSONType, Wave, WaveRoom, WaveRoomMember


class TestWaveRoom:
    id = 'fake-room-id'
    name = 'Тестовая комната'
    status = 'ENABLED'
    timestamp = '2020-01-01T00:00:00Z'

    def test_expected_values(self, wave_room: WaveRoom, wave_room_member: WaveRoomMember, wave: Wave) -> None:
        assert wave_room.id == self.id
        assert wave_room.name == self.name
        assert wave_room.owner == wave_room_member
        assert wave_room.members == [wave_room_member]
        assert wave_room.wave == wave
        assert wave_room.status == self.status
        assert wave_room.timestamp == self.timestamp

    def test_de_json_none(self, client: Client) -> None:
        assert WaveRoom.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveRoom.de_list([], client) == []

    def test_de_json_all(self, client: Client, wave_room_member: WaveRoomMember, wave: Wave) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'name': self.name,
            'owner': wave_room_member.to_dict(),
            'members': [wave_room_member.to_dict()],
            'wave': wave.to_dict(),
            'status': self.status,
            'timestamp': self.timestamp,
        }

        result = WaveRoom.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.name == self.name
        assert result.owner == wave_room_member
        assert result.members == [wave_room_member]
        assert result.wave == wave
        assert result.status == self.status
        assert result.timestamp == self.timestamp

    def test_equality(self) -> None:
        a = WaveRoom(id=self.id)
        b = WaveRoom(id='other')
        c = WaveRoom(id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
