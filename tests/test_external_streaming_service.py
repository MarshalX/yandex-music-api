from typing import Dict

from yandex_music import Client, ExternalStreamingService, JSONType


class TestExternalStreamingService:
    name = 'Test Service'
    logo_url = 'https://example.com/logo'

    def test_expected_values(self, external_streaming_service: ExternalStreamingService) -> None:
        assert external_streaming_service.name == self.name
        assert external_streaming_service.logo_url == self.logo_url

    def test_de_json_none(self, client: Client) -> None:
        assert ExternalStreamingService.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ExternalStreamingService.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'name': self.name}

        result = ExternalStreamingService.de_json(json_dict, client)

        assert result is not None
        assert result.name == self.name

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'name': self.name,
            'logoUrl': self.logo_url,
        }

        result = ExternalStreamingService.de_json(json_dict, client)

        assert result is not None
        assert result.name == self.name
        assert result.logo_url == self.logo_url

    def test_equality(self) -> None:
        a = ExternalStreamingService(name=self.name)
        b = ExternalStreamingService(name='other')
        c = ExternalStreamingService(name=self.name)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
