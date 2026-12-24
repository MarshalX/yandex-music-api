from typing import Dict

from yandex_music import Client, JSONType, SearchBestAlbum, SearchBestReleases, Track


class TestSearchBestReleases:
    has_recent_releases = True

    def test_expected_values(
        self, search_best_releases: SearchBestReleases, search_best_album: SearchBestAlbum, track: Track
    ) -> None:
        assert search_best_releases.releases == [search_best_album]
        assert search_best_releases.has_recent_releases is self.has_recent_releases
        assert search_best_releases.top_tracks == [track]

    def test_de_json_none(self, client: Client) -> None:
        assert SearchBestReleases.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchBestReleases.de_list([], client) == []

    def test_de_json_all(self, client: Client, search_best_album: SearchBestAlbum, track: Track) -> None:
        json_dict: Dict[str, JSONType] = {
            'releases': [search_best_album.to_dict()],
            'hasRecentReleases': self.has_recent_releases,
            'topTracks': [track.to_dict()],
        }

        result = SearchBestReleases.de_json(json_dict, client)

        assert result is not None
        assert result.releases == [search_best_album]
        assert result.has_recent_releases is self.has_recent_releases
        assert result.top_tracks == [track]

    def test_equality(self, search_best_album: SearchBestAlbum, track: Track) -> None:
        a = SearchBestReleases(
            releases=[search_best_album], has_recent_releases=self.has_recent_releases, top_tracks=[track]
        )
        b = SearchBestReleases(releases=[], has_recent_releases=self.has_recent_releases, top_tracks=[track])
        c = SearchBestReleases(
            releases=[search_best_album], has_recent_releases=self.has_recent_releases, top_tracks=[track]
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
