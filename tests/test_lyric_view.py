from typing import Dict

from yandex_music import Client, JSONType, LyricView


class TestLyricView:
    id = '00000000-0000-0000-0000-000000000001'
    track_id = '12345'
    lyric_id = 100500
    external_lyric_id = '200600'
    major_id = 560
    lyric_format = 'LRC'
    album_id = '678'
    playlist_id = '100500:3'
    major_label_clicks = 1

    def test_expected_values(self, lyric_view: LyricView) -> None:
        assert lyric_view.id == self.id
        assert lyric_view.track_id == self.track_id
        assert lyric_view.lyric_id == self.lyric_id
        assert lyric_view.external_lyric_id == self.external_lyric_id
        assert lyric_view.major_id == self.major_id
        assert lyric_view.lyric_format == self.lyric_format
        assert lyric_view.album_id == self.album_id
        assert lyric_view.playlist_id == self.playlist_id
        assert lyric_view.major_label_clicks == self.major_label_clicks

    def test_de_json_none(self, client: Client) -> None:
        assert LyricView.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LyricView.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'trackId': self.track_id,
            'lyricId': self.lyric_id,
            'externalLyricId': self.external_lyric_id,
            'majorId': self.major_id,
            'lyricFormat': self.lyric_format,
            'albumId': self.album_id,
            'playlistId': self.playlist_id,
            'majorLabelClicks': self.major_label_clicks,
        }

        result = LyricView.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.track_id == self.track_id
        assert result.lyric_id == self.lyric_id
        assert result.external_lyric_id == self.external_lyric_id
        assert result.major_id == self.major_id
        assert result.lyric_format == self.lyric_format
        assert result.album_id == self.album_id
        assert result.playlist_id == self.playlist_id
        assert result.major_label_clicks == self.major_label_clicks

    def test_equality(self) -> None:
        a = LyricView(id=self.id, track_id=self.track_id, lyric_id=self.lyric_id)
        b = LyricView(id='other', track_id=self.track_id, lyric_id=self.lyric_id)
        c = LyricView(id=self.id, track_id=self.track_id, lyric_id=self.lyric_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
