from typing import Dict

from yandex_music import Client, DynamicPageAnchor, DynamicPageTrigger, JSONType


class TestDynamicPageAnchor:
    anchor_id = 'anchor_1'

    def test_expected_values(
        self, dynamic_page_anchor: DynamicPageAnchor, dynamic_page_trigger: DynamicPageTrigger
    ) -> None:
        assert dynamic_page_anchor.anchor_id == self.anchor_id
        assert dynamic_page_anchor.triggers == [dynamic_page_trigger]

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageAnchor.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageAnchor.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'anchorId': self.anchor_id}

        result = DynamicPageAnchor.de_json(json_dict, client)

        assert result is not None
        assert result.anchor_id == self.anchor_id

    def test_de_json_all(self, client: Client, dynamic_page_trigger: DynamicPageTrigger) -> None:
        json_dict: Dict[str, JSONType] = {
            'anchorId': self.anchor_id,
            'triggers': [dynamic_page_trigger.to_dict()],
        }

        result = DynamicPageAnchor.de_json(json_dict, client)

        assert result is not None
        assert result.anchor_id == self.anchor_id
        assert result.triggers == [dynamic_page_trigger]

    def test_equality(self, dynamic_page_trigger: DynamicPageTrigger) -> None:
        a = DynamicPageAnchor(anchor_id=self.anchor_id, triggers=[dynamic_page_trigger])
        b = DynamicPageAnchor(anchor_id='other', triggers=[dynamic_page_trigger])
        c = DynamicPageAnchor(anchor_id=self.anchor_id, triggers=[dynamic_page_trigger])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
