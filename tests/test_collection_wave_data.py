from typing import Dict

from yandex_music import Client, CollectionWaveData, JSONType, Wave, WaveAgent, WaveRoom


class TestCollectionWaveData:
    def test_expected_values(
        self, collection_wave_data: CollectionWaveData, wave: Wave, wave_agent: WaveAgent, wave_room: WaveRoom
    ) -> None:
        assert collection_wave_data.wave == wave
        assert collection_wave_data.agent == wave_agent
        assert collection_wave_data.room == wave_room

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionWaveData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionWaveData.de_list([], client) == []

    def test_de_json_all(self, client: Client, wave: Wave, wave_agent: WaveAgent, wave_room: WaveRoom) -> None:
        json_dict: Dict[str, JSONType] = {
            'wave': wave.to_dict(),
            'agent': wave_agent.to_dict(),
            'room': wave_room.to_dict(),
        }

        result = CollectionWaveData.de_json(json_dict, client)

        assert result is not None
        assert result.wave == wave
        assert result.agent == wave_agent
        assert result.room == wave_room

    def test_equality(self, wave: Wave, wave_agent: WaveAgent, wave_room: WaveRoom) -> None:
        a = CollectionWaveData(wave=wave, agent=wave_agent, room=wave_room)
        b = CollectionWaveData(wave=None, agent=wave_agent, room=wave_room)
        c = CollectionWaveData(wave=wave, agent=wave_agent, room=wave_room)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
