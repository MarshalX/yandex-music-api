from typing import Dict

from yandex_music import (
    Client,
    CollectionSyncPlaylists,
    CollectionSyncPresaves,
    CollectionSyncSection,
    CollectionSyncSections,
    JSONType,
)


class TestCollectionSyncSections:
    def test_expected_values(
        self,
        collection_sync_sections: CollectionSyncSections,
        collection_sync_section: CollectionSyncSection,
        collection_sync_playlists: CollectionSyncPlaylists,
        collection_sync_presaves: CollectionSyncPresaves,
    ) -> None:
        assert collection_sync_sections.liked_tracks == collection_sync_section
        assert collection_sync_sections.liked_albums == collection_sync_section
        assert collection_sync_sections.liked_artists == collection_sync_section
        assert collection_sync_sections.liked_clips == collection_sync_section
        assert collection_sync_sections.liked_waves == collection_sync_section
        assert collection_sync_sections.liked_playlists == collection_sync_playlists
        assert collection_sync_sections.own_playlists == collection_sync_playlists
        assert collection_sync_sections.presaved_albums == collection_sync_presaves

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncSections.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncSections.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        collection_sync_section: CollectionSyncSection,
        collection_sync_playlists: CollectionSyncPlaylists,
        collection_sync_presaves: CollectionSyncPresaves,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'likedTracks': collection_sync_section.to_dict(),
            'likedAlbums': collection_sync_section.to_dict(),
            'likedArtists': collection_sync_section.to_dict(),
            'likedClips': collection_sync_section.to_dict(),
            'likedWaves': collection_sync_section.to_dict(),
            'likedPlaylists': collection_sync_playlists.to_dict(),
            'ownPlaylists': collection_sync_playlists.to_dict(),
            'presavedAlbums': collection_sync_presaves.to_dict(),
        }

        result = CollectionSyncSections.de_json(json_dict, client)

        assert result is not None
        assert result.liked_tracks == collection_sync_section
        assert result.liked_albums == collection_sync_section
        assert result.liked_artists == collection_sync_section
        assert result.liked_clips == collection_sync_section
        assert result.liked_waves == collection_sync_section
        assert result.liked_playlists == collection_sync_playlists
        assert result.own_playlists == collection_sync_playlists
        assert result.presaved_albums == collection_sync_presaves

    def test_equality(
        self,
        collection_sync_section: CollectionSyncSection,
        collection_sync_playlists: CollectionSyncPlaylists,
        collection_sync_presaves: CollectionSyncPresaves,
    ) -> None:
        a = CollectionSyncSections(
            liked_tracks=collection_sync_section,
            liked_albums=collection_sync_section,
            liked_artists=collection_sync_section,
            liked_clips=collection_sync_section,
            liked_waves=collection_sync_section,
            liked_playlists=collection_sync_playlists,
            own_playlists=collection_sync_playlists,
            presaved_albums=collection_sync_presaves,
        )
        b = CollectionSyncSections(
            liked_tracks=None,
            liked_albums=collection_sync_section,
            liked_artists=collection_sync_section,
            liked_clips=collection_sync_section,
            liked_waves=collection_sync_section,
            liked_playlists=collection_sync_playlists,
            own_playlists=collection_sync_playlists,
            presaved_albums=collection_sync_presaves,
        )
        c = CollectionSyncSections(
            liked_tracks=collection_sync_section,
            liked_albums=collection_sync_section,
            liked_artists=collection_sync_section,
            liked_clips=collection_sync_section,
            liked_waves=collection_sync_section,
            liked_playlists=collection_sync_playlists,
            own_playlists=collection_sync_playlists,
            presaved_albums=collection_sync_presaves,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
