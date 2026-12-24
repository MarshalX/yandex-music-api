from typing import Dict

from yandex_music import Client, JSONType, PlayerInformer, PlayerInformerAnalytics, PlayerInformerEntry


class TestPlayerInformerEntry:
    index_in_batch = 24
    artist_id = 'fake-artist-id'
    error = 'fake-error'

    def test_expected_values(
        self,
        player_informer_entry: PlayerInformerEntry,
        player_informer: PlayerInformer,
        player_informer_analytics: PlayerInformerAnalytics,
    ) -> None:
        assert player_informer_entry.index_in_batch == self.index_in_batch
        assert player_informer_entry.artist_id == self.artist_id
        assert player_informer_entry.informer == player_informer
        assert player_informer_entry.error == self.error
        assert player_informer_entry.analytics_payload == player_informer_analytics

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformerEntry.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformerEntry.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, player_informer: PlayerInformer, player_informer_analytics: PlayerInformerAnalytics
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'indexInBatch': self.index_in_batch,
            'artistId': self.artist_id,
            'informer': player_informer.to_dict(),
            'error': self.error,
            'analyticsPayload': player_informer_analytics.to_dict(),
        }

        result = PlayerInformerEntry.de_json(json_dict, client)

        assert result is not None
        assert result.index_in_batch == self.index_in_batch
        assert result.artist_id == self.artist_id
        assert result.informer == player_informer
        assert result.error == self.error
        assert result.analytics_payload == player_informer_analytics

    def test_equality(self, player_informer: PlayerInformer) -> None:
        a = PlayerInformerEntry(index_in_batch=self.index_in_batch, artist_id=self.artist_id, informer=player_informer)
        b = PlayerInformerEntry(index_in_batch=None, artist_id=self.artist_id, informer=player_informer)
        c = PlayerInformerEntry(index_in_batch=self.index_in_batch, artist_id=self.artist_id, informer=player_informer)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
