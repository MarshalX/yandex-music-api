from typing import Dict

from yandex_music import Client, JSONType, LandingItemsWeb, LandingItemsWebMeta


class TestLandingItemsWeb:
    def test_expected_values(
        self, landing_items_web: LandingItemsWeb, landing_items_web_meta: LandingItemsWebMeta
    ) -> None:
        assert landing_items_web.meta == landing_items_web_meta

    def test_de_json_none(self, client: Client) -> None:
        assert LandingItemsWeb.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LandingItemsWeb.de_list([], client) == []

    def test_de_json_all(self, client: Client, landing_items_web_meta: LandingItemsWebMeta) -> None:
        json_dict: Dict[str, JSONType] = {
            'meta': landing_items_web_meta.to_dict(),
        }

        result = LandingItemsWeb.de_json(json_dict, client)

        assert result is not None
        assert result.meta == landing_items_web_meta

    def test_equality(self, landing_items_web_meta: LandingItemsWebMeta) -> None:
        a = LandingItemsWeb(meta=landing_items_web_meta)
        b = LandingItemsWeb(meta=None)
        c = LandingItemsWeb(meta=landing_items_web_meta)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
