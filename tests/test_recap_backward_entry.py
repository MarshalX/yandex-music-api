from typing import Dict

from yandex_music import Client, JSONType, RecapAnimation, RecapBackwardEntry, RecapVideo


class TestRecapBackwardEntry:
    type = 'fake-type'

    def test_expected_values(
        self, recap_backward_entry: RecapBackwardEntry, recap_animation: RecapAnimation, recap_video: RecapVideo
    ) -> None:
        assert recap_backward_entry.type == self.type
        assert recap_backward_entry.animation == recap_animation
        assert recap_backward_entry.video == recap_video

    def test_de_json_none(self, client: Client) -> None:
        assert RecapBackwardEntry.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapBackwardEntry.de_list([], client) == []

    def test_de_json_all(self, client: Client, recap_animation: RecapAnimation, recap_video: RecapVideo) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'animation': recap_animation.to_dict(),
            'video': recap_video.to_dict(),
        }

        result = RecapBackwardEntry.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.animation == recap_animation
        assert result.video == recap_video

    def test_equality(self, recap_animation: RecapAnimation) -> None:
        a = RecapBackwardEntry(type=self.type, animation=recap_animation)
        b = RecapBackwardEntry(type=None, animation=recap_animation)
        c = RecapBackwardEntry(type=self.type, animation=recap_animation)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
