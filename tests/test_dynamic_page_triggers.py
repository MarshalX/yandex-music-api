from typing import Dict

from yandex_music import Client, DynamicPageAnchor, DynamicPageTriggers, JSONType


class TestDynamicPageTriggers:
    def test_expected_values(
        self, dynamic_page_triggers: DynamicPageTriggers, dynamic_page_anchor: DynamicPageAnchor
    ) -> None:
        assert dynamic_page_triggers.triggers == [dynamic_page_anchor]

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageTriggers.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageTriggers.de_list([], client) == []

    def test_de_json_required(self, client: Client, dynamic_page_anchor: DynamicPageAnchor) -> None:
        json_dict: Dict[str, JSONType] = {'triggers': [dynamic_page_anchor.to_dict()]}

        result = DynamicPageTriggers.de_json(json_dict, client)

        assert result is not None
        assert result.triggers == [dynamic_page_anchor]

    def test_de_json_all(self, client: Client, dynamic_page_anchor: DynamicPageAnchor) -> None:
        json_dict: Dict[str, JSONType] = {
            'triggers': [dynamic_page_anchor.to_dict()],
        }

        result = DynamicPageTriggers.de_json(json_dict, client)

        assert result is not None
        assert result.triggers == [dynamic_page_anchor]

    def test_equality(self, dynamic_page_anchor: DynamicPageAnchor) -> None:
        a = DynamicPageTriggers(triggers=[dynamic_page_anchor])
        b = DynamicPageTriggers(triggers=None)
        c = DynamicPageTriggers(triggers=[dynamic_page_anchor])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
