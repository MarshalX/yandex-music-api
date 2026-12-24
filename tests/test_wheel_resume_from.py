from typing import Dict

from yandex_music import Client, JSONType, WheelResumeFrom


class TestWheelResumeFrom:
    track_id = 'fake-track-id'
    start_position_sec = 18.5

    def test_expected_values(self, wheel_resume_from: WheelResumeFrom) -> None:
        assert wheel_resume_from.track_id == self.track_id
        assert wheel_resume_from.start_position_sec == self.start_position_sec

    def test_de_json_none(self, client: Client) -> None:
        assert WheelResumeFrom.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WheelResumeFrom.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'trackId': self.track_id,
            'startPositionSec': self.start_position_sec,
        }

        result = WheelResumeFrom.de_json(json_dict, client)

        assert result is not None
        assert result.track_id == self.track_id
        assert result.start_position_sec == self.start_position_sec

    def test_equality(self) -> None:
        a = WheelResumeFrom(track_id=self.track_id, start_position_sec=self.start_position_sec)
        b = WheelResumeFrom(track_id=None, start_position_sec=self.start_position_sec)
        c = WheelResumeFrom(track_id=self.track_id, start_position_sec=self.start_position_sec)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
