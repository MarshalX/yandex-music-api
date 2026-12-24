from yandex_music import Client, Concert


class TestConcertRank:
    id = 'concert-1'
    rank = 7

    def test_default(self) -> None:
        assert Concert(self.id).rank is None

    def test_de_json(self, client: Client) -> None:
        concert = Concert.de_json({'id': self.id, 'rank': self.rank}, client)
        assert concert is not None

        assert concert.id == self.id
        assert concert.rank == self.rank
