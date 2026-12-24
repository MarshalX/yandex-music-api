from typing import Dict

from yandex_music import Client, JSONType, LyricViewsStatus


class TestLyricViewsStatus:
    status = 'ok'

    def test_expected_values(self, lyric_views_status: LyricViewsStatus) -> None:
        assert lyric_views_status.status == self.status

    def test_de_json_none(self, client: Client) -> None:
        assert LyricViewsStatus.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LyricViewsStatus.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'status': self.status,
        }

        result = LyricViewsStatus.de_json(json_dict, client)

        assert result is not None
        assert result.status == self.status

    def test_equality(self) -> None:
        a = LyricViewsStatus(status=self.status)
        b = LyricViewsStatus(status='other')
        c = LyricViewsStatus(status=self.status)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
