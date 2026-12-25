from typing import Dict

from yandex_music import Client, JSONType, SkeletonWavesTab, SkeletonWavesTabs


class TestSkeletonWavesTabs:
    def test_expected_values(
        self, skeleton_waves_tabs: SkeletonWavesTabs, skeleton_waves_tab: SkeletonWavesTab
    ) -> None:
        assert skeleton_waves_tabs.waves == [skeleton_waves_tab]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonWavesTabs.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_waves_tab: SkeletonWavesTab) -> None:
        json_dict: Dict[str, JSONType] = {
            'waves': [skeleton_waves_tab.to_dict()],
        }

        result = SkeletonWavesTabs.de_json(json_dict, client)

        assert result is not None
        assert result.waves == [skeleton_waves_tab]

    def test_equality(self, skeleton_waves_tab: SkeletonWavesTab) -> None:
        a = SkeletonWavesTabs(waves=[skeleton_waves_tab])
        b = SkeletonWavesTabs(waves=[])
        c = SkeletonWavesTabs(waves=[skeleton_waves_tab])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
