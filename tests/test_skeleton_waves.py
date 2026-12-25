from typing import Dict

from yandex_music import Client, JSONType, SkeletonWave, SkeletonWaves


class TestSkeletonWaves:
    def test_expected_values(self, skeleton_waves: SkeletonWaves, skeleton_wave: SkeletonWave) -> None:
        assert skeleton_waves.items == [skeleton_wave]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonWaves.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_wave: SkeletonWave) -> None:
        json_dict: Dict[str, JSONType] = {
            'items': [skeleton_wave.to_dict()],
        }

        result = SkeletonWaves.de_json(json_dict, client)

        assert result is not None
        assert result.items == [skeleton_wave]

    def test_equality(self, skeleton_wave: SkeletonWave) -> None:
        a = SkeletonWaves(items=[skeleton_wave])
        b = SkeletonWaves(items=[])
        c = SkeletonWaves(items=[skeleton_wave])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
