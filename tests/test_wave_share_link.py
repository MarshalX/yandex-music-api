from typing import Dict

from yandex_music import Client, JSONType, WaveShareLink


class TestWaveShareLink:
    share_id = 'fake-share-id'

    def test_expected_values(self, wave_share_link: WaveShareLink) -> None:
        assert wave_share_link.share_id == self.share_id

    def test_de_json_none(self, client: Client) -> None:
        assert WaveShareLink.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveShareLink.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'shareId': self.share_id,
        }

        result = WaveShareLink.de_json(json_dict, client)

        assert result is not None
        assert result.share_id == self.share_id

    def test_equality(self) -> None:
        a = WaveShareLink(share_id=self.share_id)
        b = WaveShareLink(share_id='other')
        c = WaveShareLink(share_id=self.share_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
