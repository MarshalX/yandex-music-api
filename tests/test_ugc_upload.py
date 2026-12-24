from typing import Dict

from yandex_music import Client, JSONType, UgcUpload


class TestUgcUpload:
    post_target = 'https://loader.example.net/upload-target/1'
    poll_result = 'https://loader.example.net/request-status/1'
    ugc_track_id = '00000000-0000-0000-0000-000000000002'

    def test_expected_values(self, ugc_upload: UgcUpload) -> None:
        assert ugc_upload.post_target == self.post_target
        assert ugc_upload.poll_result == self.poll_result
        assert ugc_upload.ugc_track_id == self.ugc_track_id

    def test_de_json_none(self, client: Client) -> None:
        assert UgcUpload.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert UgcUpload.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'post-target': self.post_target,
            'poll-result': self.poll_result,
            'ugc-track-id': self.ugc_track_id,
        }

        result = UgcUpload.de_json(json_dict, client)

        assert result is not None
        assert result.post_target == self.post_target
        assert result.poll_result == self.poll_result
        assert result.ugc_track_id == self.ugc_track_id

    def test_equality(self) -> None:
        a = UgcUpload(post_target=self.post_target, poll_result=self.poll_result, ugc_track_id=self.ugc_track_id)
        b = UgcUpload(post_target='other', poll_result=self.poll_result, ugc_track_id=self.ugc_track_id)
        c = UgcUpload(post_target=self.post_target, poll_result=self.poll_result, ugc_track_id=self.ugc_track_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
