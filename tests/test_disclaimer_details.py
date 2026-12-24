from typing import Dict

from yandex_music import Client, DisclaimerDetails, JSONType


class TestDisclaimerDetails:
    text = 'Подробнее'
    url = 'https://example.com/details'

    def test_expected_values(self, disclaimer_details: DisclaimerDetails) -> None:
        assert disclaimer_details.text == self.text
        assert disclaimer_details.url == self.url

    def test_de_json_none(self, client: Client) -> None:
        assert DisclaimerDetails.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DisclaimerDetails.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'text': self.text}

        result = DisclaimerDetails.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'text': self.text,
            'url': self.url,
        }

        result = DisclaimerDetails.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text
        assert result.url == self.url

    def test_equality(self) -> None:
        a = DisclaimerDetails(text=self.text, url=self.url)
        b = DisclaimerDetails(text='other', url=self.url)
        c = DisclaimerDetails(text=self.text, url=self.url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
