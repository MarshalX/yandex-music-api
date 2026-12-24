from typing import Dict

from yandex_music import Client, Cover, JSONType, WaveRoomMember


class TestWaveRoomMember:
    uid = 12345
    name = 'Тестовый участник'
    status = 'ACTIVE'

    def test_expected_values(self, wave_room_member: WaveRoomMember, cover: Cover) -> None:
        assert wave_room_member.uid == self.uid
        assert wave_room_member.name == self.name
        assert wave_room_member.cover == cover
        assert wave_room_member.status == self.status

    def test_de_json_none(self, client: Client) -> None:
        assert WaveRoomMember.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveRoomMember.de_list([], client) == []

    def test_de_json_all(self, client: Client, cover: Cover) -> None:
        json_dict: Dict[str, JSONType] = {
            'uid': self.uid,
            'name': self.name,
            'cover': cover.to_dict(),
            'status': self.status,
        }

        result = WaveRoomMember.de_json(json_dict, client)

        assert result is not None
        assert result.uid == self.uid
        assert result.name == self.name
        assert result.cover == cover
        assert result.status == self.status

    def test_equality(self) -> None:
        a = WaveRoomMember(uid=self.uid)
        b = WaveRoomMember(uid=0)
        c = WaveRoomMember(uid=self.uid)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
