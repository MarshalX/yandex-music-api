from typing import Dict

from yandex_music import Client, DisclaimerDetails, DisclaimerInfo, JSONType


class TestDisclaimerInfo:
    id = 'test_disclaimer'
    type = 'modal'
    reason = 'policy'
    title = 'Тестовый дисклеймер'
    description = 'Тестовое описание'

    def test_expected_values(self, disclaimer_info: DisclaimerInfo, disclaimer_details: DisclaimerDetails) -> None:
        assert disclaimer_info.id == self.id
        assert disclaimer_info.type == self.type
        assert disclaimer_info.reason == self.reason
        assert disclaimer_info.title == self.title
        assert disclaimer_info.description == self.description
        assert disclaimer_info.details == disclaimer_details

    def test_de_json_none(self, client: Client) -> None:
        assert DisclaimerInfo.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DisclaimerInfo.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'id': self.id}

        result = DisclaimerInfo.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id

    def test_de_json_all(self, client: Client, disclaimer_details: DisclaimerDetails) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'type': self.type,
            'reason': self.reason,
            'title': self.title,
            'description': self.description,
            'details': disclaimer_details.to_dict(),
        }

        result = DisclaimerInfo.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.type == self.type
        assert result.reason == self.reason
        assert result.title == self.title
        assert result.description == self.description
        assert result.details == disclaimer_details

    def test_equality(self) -> None:
        a = DisclaimerInfo(id=self.id)
        b = DisclaimerInfo(id='other')
        c = DisclaimerInfo(id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
