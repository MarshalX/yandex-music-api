from typing import Dict

from yandex_music import Client, JSONType, SkeletonWave, SkeletonWavesTab


class TestSkeletonWavesTab:
    id = 'fake-tab'
    title = 'Тестовая вкладка'

    def test_expected_values(self, skeleton_waves_tab: SkeletonWavesTab, skeleton_wave: SkeletonWave) -> None:
        assert skeleton_waves_tab.id == self.id
        assert skeleton_waves_tab.title == self.title
        assert skeleton_waves_tab.items == [skeleton_wave]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonWavesTab.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_wave: SkeletonWave) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'items': [skeleton_wave.to_dict()],
        }

        result = SkeletonWavesTab.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.items == [skeleton_wave]

    def test_equality(self, skeleton_wave: SkeletonWave) -> None:
        a = SkeletonWavesTab(id=self.id, title=self.title, items=[skeleton_wave])
        b = SkeletonWavesTab(id='other', title=self.title, items=[skeleton_wave])
        c = SkeletonWavesTab(id=self.id, title=self.title, items=[skeleton_wave])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
