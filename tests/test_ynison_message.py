import math
from typing import Callable, Dict, List

import pytest

pytest.importorskip('websockets')
pytest.importorskip('betterproto')

import betterproto

from yandex_music.ynison.models import ynison_state

_READER = '__getattribute__'


class TestYnisonMessage:
    def test_unselected_oneof_is_empty(self) -> None:
        playable = ynison_state.Playable().from_dict({'trackInfo': {'trackSourceKey': 3}})

        assert playable.video_clip_info == ynison_state.VideoClipInfo()
        assert playable.track_info.track_source_key == 3
        assert playable.to_dict() == {'trackInfo': {'trackSourceKey': 3}}

    def test_last_oneof_field_in_constructor_is_selected(self) -> None:
        playable = ynison_state.Playable(
            video_clip_info=ynison_state.VideoClipInfo(),
            track_info=ynison_state.TrackInfo(track_source_key=3),
        )

        name, value = betterproto.which_one_of(playable, 'additional_info_optional')

        assert name == 'track_info'
        assert value == ynison_state.TrackInfo(track_source_key=3)

    def test_from_dict_fills_message(self) -> None:
        playable = ynison_state.Playable(title='Title')

        result = playable.from_dict({'playableId': '1'})

        assert result is playable
        assert playable.to_dict() == {'playableId': '1', 'title': 'Title'}

    def test_from_dict_of_class_creates_message(self) -> None:
        name = 'from_dict'
        create: Callable[[Dict[str, object]], ynison_state.Playable] = getattr(ynison_state.Playable, name)

        first = create({'playableId': '1', 'newField': 1})
        second = create({'title': 'Title'})

        assert isinstance(first, ynison_state.Playable)
        assert first.to_dict() == {'playableId': '1', 'newField': 1}
        assert second.to_dict() == {'title': 'Title'}

    def test_default_values_are_independent(self) -> None:
        first = ynison_state.PlayerQueue()
        second = ynison_state.PlayerQueue()

        first.playable_list.append(ynison_state.Playable(playable_id='1'))
        first.options.repeat_mode = ynison_state.PlayerStateOptionsRepeatMode.ALL

        assert second.playable_list == []
        assert second.options.repeat_mode == ynison_state.PlayerStateOptionsRepeatMode.UNSPECIFIED
        assert len(first.playable_list) == 1
        assert first.options.repeat_mode == ynison_state.PlayerStateOptionsRepeatMode.ALL

    @pytest.mark.parametrize(
        ('value', 'expected'), [('Infinity', math.inf), ('-Infinity', -math.inf), ('1.5', 1.5), (2, 2)]
    )
    def test_float_is_parsed_from_string(self, value: object, expected: float) -> None:
        status = ynison_state.PlayingStatus().from_dict({'playbackSpeed': value})

        assert status.playback_speed == expected

    def test_nan_is_parsed_from_string(self) -> None:
        status = ynison_state.PlayingStatus().from_dict({'playbackSpeed': 'NaN'})

        assert math.isnan(status.playback_speed)

    def test_missing_attribute_is_reported(self) -> None:
        name = 'absent'

        with pytest.raises(AttributeError, match=name):
            _ = getattr(ynison_state.Playable(), name)

    def test_filled_fields_are_read_directly(self, monkeypatch: pytest.MonkeyPatch) -> None:
        playable = ynison_state.Playable().from_dict({'playableId': '1', 'trackInfo': {'trackSourceKey': 3}})
        names: List[str] = []

        def read(message: betterproto.Message, name: str) -> object:
            names.append(name)
            return object.__getattribute__(message, name)

        if _READER in vars(betterproto.Message):
            monkeypatch.setattr(betterproto.Message, _READER, read)

        assert playable.playable_id == '1'
        assert playable.title == ''
        assert names == []
