from yandex_music import Client, MasterhubSubscription


class TestMasterhubSubscription:
    def test_de_json_none(self, client: Client) -> None:
        assert MasterhubSubscription.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        subscription = MasterhubSubscription.de_json({'novel': 1}, client)

        assert isinstance(subscription, MasterhubSubscription)
        assert subscription.to_dict() == {}
