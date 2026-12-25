from dataclasses import replace
from typing import List, Optional, Union

import pytest

from yandex_music import Album, Track, TrackId, TrackShort
from yandex_music.exceptions import IdMissingError
from yandex_music.utils.difference import Difference, TrackIdData, TrackIdSource

FROM_DICT: TrackIdData = {'id': 12345, 'album_id': 678}


class TestDifference:
    @pytest.mark.parametrize(
        ('track', 'expected'),
        [
            (FROM_DICT, {'id': 12345, 'albumId': 678}),
            ({'id': '12345', 'album_id': '678'}, {'id': '12345', 'albumId': '678'}),
            (TrackId(id=12345, album_id=678), {'id': 12345, 'albumId': 678}),
            (TrackId(track_id=12345, album_id=678), {'id': 12345, 'albumId': 678}),
            (TrackId(id=12345, track_id=0, album_id=678), {'id': 12345, 'albumId': 678}),
            ('12345:678', {'id': '12345', 'albumId': '678'}),
            (TrackShort(id=12345, timestamp='', album_id='678'), {'id': 12345, 'albumId': '678'}),
        ],
    )
    def test_add_insert_track(self, track: TrackIdSource, expected: TrackIdData) -> None:
        diff = Difference().add_insert(3, track)

        assert diff.operations == [{'op': 'insert', 'at': 3, 'tracks': [expected]}]

    def test_add_insert_tracks(self) -> None:
        tracks: List[TrackIdSource] = [
            FROM_DICT,
            TrackId(id=2, album_id=3),
            '4:5',
            TrackShort(id=6, timestamp='', album_id='7'),
        ]

        diff = Difference().add_insert(0, tracks)

        expected = [
            {'id': 12345, 'albumId': 678},
            {'id': 2, 'albumId': 3},
            {'id': '4', 'albumId': '5'},
            {'id': 6, 'albumId': '7'},
        ]
        assert diff.operations == [{'op': 'insert', 'at': 0, 'tracks': expected}]

    @pytest.mark.parametrize('album_id', [None, ''])
    def test_add_insert_track_from_playlist(self, track: Track, album: Album, album_id: Optional[str]) -> None:
        track_short = TrackShort(id=12345, timestamp='', album_id=album_id, track=replace(track, albums=[album]))

        diff = Difference().add_insert(0, track_short)

        assert diff.operations == [{'op': 'insert', 'at': 0, 'tracks': [{'id': 12345, 'albumId': album.id}]}]

    def test_add_insert_track_without_albums(self, track: Track) -> None:
        track_short = TrackShort(id=12345, timestamp='', track=replace(track, albums=[]))

        with pytest.raises(IdMissingError):
            _ = Difference().add_insert(0, track_short)

    @pytest.mark.parametrize(
        'track',
        [
            '12345',
            '12345:',
            ':678',
            '',
            TrackId(id=12345),
            TrackId(album_id=678),
            TrackId(),
            TrackShort(id=12345, timestamp=''),
        ],
    )
    def test_add_insert_without_id(self, track: Union[str, TrackId, TrackShort]) -> None:
        diff = Difference()

        with pytest.raises(IdMissingError):
            _ = diff.add_insert(0, track)

        assert diff.operations == []

    def test_add_insert_at_same_index(self) -> None:
        diff = Difference().add_insert(1, '1:2').add_delete(0, 1).add_insert(0, '3:4').add_insert(1, ['5:6', '7:8'])

        assert diff.operations == [
            {
                'op': 'insert',
                'at': 1,
                'tracks': [{'id': '1', 'albumId': '2'}, {'id': '5', 'albumId': '6'}, {'id': '7', 'albumId': '8'}],
            },
            {'op': 'delete', 'from': 0, 'to': 1},
            {'op': 'insert', 'at': 0, 'tracks': [{'id': '3', 'albumId': '4'}]},
        ]

    def test_operations_order(self) -> None:
        diff = Difference().add_delete(0, 2).add_insert(0, '1:2')

        assert [operation['op'] for operation in diff.operations] == ['delete', 'insert']
