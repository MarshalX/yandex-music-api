from typing import Dict

from yandex_music import Client, DynamicPageContent, DynamicPageTrigger, DynamicPageTriggerMeta, JSONType


class TestDynamicPageTrigger:
    screen_id = 'screen_1'
    feedback_token = 'feedback_token_1'
    anchor_id = 'anchor_1'

    def test_expected_values(
        self,
        dynamic_page_trigger: DynamicPageTrigger,
        dynamic_page_content: DynamicPageContent,
        dynamic_page_trigger_meta: DynamicPageTriggerMeta,
    ) -> None:
        assert dynamic_page_trigger.screen_id == self.screen_id
        assert dynamic_page_trigger.feedback_token == self.feedback_token
        assert dynamic_page_trigger.anchor_id == self.anchor_id
        assert dynamic_page_trigger.data == dynamic_page_content
        assert dynamic_page_trigger.div == dynamic_page_content
        assert dynamic_page_trigger.meta == dynamic_page_trigger_meta

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageTrigger.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageTrigger.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'screenId': self.screen_id}

        result = DynamicPageTrigger.de_json(json_dict, client)

        assert result is not None
        assert result.screen_id == self.screen_id

    def test_de_json_all(
        self,
        client: Client,
        dynamic_page_content: DynamicPageContent,
        dynamic_page_trigger_meta: DynamicPageTriggerMeta,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'screenId': self.screen_id,
            'feedbackToken': self.feedback_token,
            'anchorId': self.anchor_id,
            'data': dynamic_page_content.to_dict(),
            'div': dynamic_page_content.to_dict(),
            'meta': dynamic_page_trigger_meta.to_dict(),
        }

        result = DynamicPageTrigger.de_json(json_dict, client)

        assert result is not None
        assert result.screen_id == self.screen_id
        assert result.feedback_token == self.feedback_token
        assert result.anchor_id == self.anchor_id
        assert result.data == dynamic_page_content
        assert result.div == dynamic_page_content
        assert result.meta == dynamic_page_trigger_meta

    def test_equality(self) -> None:
        a = DynamicPageTrigger(screen_id=self.screen_id, feedback_token=self.feedback_token)
        b = DynamicPageTrigger(screen_id='other', feedback_token=self.feedback_token)
        c = DynamicPageTrigger(screen_id=self.screen_id, feedback_token=self.feedback_token)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
