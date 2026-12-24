from typing import Dict

from yandex_music import Client, JSONType, RecapContent, RecapContentData, RecapDisclaimer


class TestRecapContent:
    type = 'COMPOSITE_CONTENT_STORIES'

    def test_expected_values(
        self, recap_content: RecapContent, recap_content_data: RecapContentData, recap_disclaimer: RecapDisclaimer
    ) -> None:
        assert recap_content.type == self.type
        assert recap_content.data == recap_content_data
        assert recap_content.disclaimer == recap_disclaimer

    def test_de_json_none(self, client: Client) -> None:
        assert RecapContent.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapContent.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, recap_content_data: RecapContentData, recap_disclaimer: RecapDisclaimer
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': recap_content_data.to_dict(),
            'disclaimer': recap_disclaimer.to_dict(),
        }

        result = RecapContent.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == recap_content_data
        assert result.disclaimer == recap_disclaimer

    def test_equality(self, recap_content_data: RecapContentData) -> None:
        a = RecapContent(type=self.type, data=recap_content_data)
        b = RecapContent(type=None, data=recap_content_data)
        c = RecapContent(type=self.type, data=recap_content_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
