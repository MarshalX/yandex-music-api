from typing import Dict

from yandex_music import (
    Client,
    JSONType,
    RecapAnimation,
    RecapBackground,
    RecapBackwardEntry,
    RecapState,
    RecapUserActions,
    RecapVideo,
)


class TestRecapState:
    id = 'fake-id'
    type = 'APPEARANCE'
    advance = 'AUTO'
    progress_percent = 16.5
    button_hidden = True

    def test_expected_values(
        self,
        recap_state: RecapState,
        recap_animation: RecapAnimation,
        recap_background: RecapBackground,
        recap_backward_entry: RecapBackwardEntry,
        recap_user_actions: RecapUserActions,
        recap_video: RecapVideo,
    ) -> None:
        assert recap_state.id == self.id
        assert recap_state.type == self.type
        assert recap_state.advance == self.advance
        assert recap_state.progress_percent == self.progress_percent
        assert recap_state.button_hidden is self.button_hidden
        assert recap_state.animation == recap_animation
        assert recap_state.video == recap_video
        assert recap_state.background == recap_background
        assert recap_state.backward_entry == recap_backward_entry
        assert recap_state.user_actions_during_transition == recap_user_actions

    def test_de_json_none(self, client: Client) -> None:
        assert RecapState.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapState.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        recap_animation: RecapAnimation,
        recap_background: RecapBackground,
        recap_backward_entry: RecapBackwardEntry,
        recap_user_actions: RecapUserActions,
        recap_video: RecapVideo,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'type': self.type,
            'advance': self.advance,
            'progressPercent': self.progress_percent,
            'buttonHidden': self.button_hidden,
            'animation': recap_animation.to_dict(),
            'video': recap_video.to_dict(),
            'background': recap_background.to_dict(),
            'backwardEntry': recap_backward_entry.to_dict(),
            'userActionsDuringTransition': recap_user_actions.to_dict(),
        }

        result = RecapState.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.type == self.type
        assert result.advance == self.advance
        assert result.progress_percent == self.progress_percent
        assert result.button_hidden is self.button_hidden
        assert result.animation == recap_animation
        assert result.video == recap_video
        assert result.background == recap_background
        assert result.backward_entry == recap_backward_entry
        assert result.user_actions_during_transition == recap_user_actions

    def test_equality(self) -> None:
        a = RecapState(id=self.id, type=self.type)
        b = RecapState(id=None, type=self.type)
        c = RecapState(id=self.id, type=self.type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
