from typing import Dict

from yandex_music import Client, ExternalStreamingLink, ExternalStreamingService, JSONType


class TestExternalStreamingLink:
    url = 'https://example.com/album'

    def test_expected_values(
        self, external_streaming_link: ExternalStreamingLink, external_streaming_service: ExternalStreamingService
    ) -> None:
        assert external_streaming_link.service == external_streaming_service
        assert external_streaming_link.url == self.url

    def test_de_json_none(self, client: Client) -> None:
        assert ExternalStreamingLink.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ExternalStreamingLink.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'url': self.url}

        result = ExternalStreamingLink.de_json(json_dict, client)

        assert result is not None
        assert result.url == self.url

    def test_de_json_all(self, client: Client, external_streaming_service: ExternalStreamingService) -> None:
        json_dict: Dict[str, JSONType] = {
            'service': external_streaming_service.to_dict(),
            'url': self.url,
        }

        result = ExternalStreamingLink.de_json(json_dict, client)

        assert result is not None
        assert result.service == external_streaming_service
        assert result.url == self.url

    def test_equality(self, external_streaming_service: ExternalStreamingService) -> None:
        a = ExternalStreamingLink(service=external_streaming_service, url=self.url)
        b = ExternalStreamingLink(service=None, url=self.url)
        c = ExternalStreamingLink(service=external_streaming_service, url=self.url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
