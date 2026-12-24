from typing import Dict

from yandex_music import Client, ExternalStreamingLink, ExternalStreamingLinks, JSONType


class TestExternalStreamingLinks:
    album_id = 12345

    def test_expected_values(
        self, external_streaming_links: ExternalStreamingLinks, external_streaming_link: ExternalStreamingLink
    ) -> None:
        assert external_streaming_links.album_id == self.album_id
        assert external_streaming_links.links == [external_streaming_link]

    def test_de_json_none(self, client: Client) -> None:
        assert ExternalStreamingLinks.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ExternalStreamingLinks.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'albumId': self.album_id}

        result = ExternalStreamingLinks.de_json(json_dict, client)

        assert result is not None
        assert result.album_id == self.album_id

    def test_de_json_all(self, client: Client, external_streaming_link: ExternalStreamingLink) -> None:
        json_dict: Dict[str, JSONType] = {
            'albumId': self.album_id,
            'links': [external_streaming_link.to_dict()],
        }

        result = ExternalStreamingLinks.de_json(json_dict, client)

        assert result is not None
        assert result.album_id == self.album_id
        assert result.links == [external_streaming_link]

    def test_equality(self, external_streaming_link: ExternalStreamingLink) -> None:
        a = ExternalStreamingLinks(album_id=self.album_id, links=[external_streaming_link])
        b = ExternalStreamingLinks(album_id=999, links=[external_streaming_link])
        c = ExternalStreamingLinks(album_id=self.album_id, links=[external_streaming_link])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
