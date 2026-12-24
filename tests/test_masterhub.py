from typing import Iterator, List

import pytest

from yandex_music import Client, JSONType, Masterhub, MasterhubSubscription
from yandex_music.utils.schema_mismatch import SchemaMismatch, reset_reported


@pytest.fixture(autouse=True)
def _reset_reported() -> Iterator[None]:
    reset_reported()
    yield
    reset_reported()


class TestMasterhub:
    def test_expected_values(self, masterhub: Masterhub) -> None:
        assert masterhub.active_subscriptions == []
        assert masterhub.available_subscriptions == []

    def test_de_json_none(self, client: Client) -> None:
        assert Masterhub.de_json({}, client) is None

    def test_de_json_all(self, masterhub: Masterhub) -> None:
        reports: List[SchemaMismatch] = []
        client = Client(on_schema_mismatch=reports.append)
        data: JSONType = {'active_subscriptions': [], 'available_subscriptions': []}

        assert Masterhub.de_json(data, client) == masterhub
        assert reports == []

    @pytest.mark.parametrize('report_unknown_fields', [False, True])
    def test_unknown_subscription_fields(self, report_unknown_fields: bool) -> None:
        reports: List[SchemaMismatch] = []
        client = Client(on_schema_mismatch=reports.append, report_unknown_fields=report_unknown_fields)
        data: JSONType = {'active_subscriptions': [{'novel': 'a'}, {'novel': 'b'}], 'available_subscriptions': []}

        masterhub = Masterhub.de_json(data, client)

        assert masterhub is not None
        assert masterhub.active_subscriptions is not None
        assert len(masterhub.active_subscriptions) == 2
        assert all(isinstance(item, MasterhubSubscription) for item in masterhub.active_subscriptions)
        shapes = [(report.model, report.unknown_field_shapes) for report in reports]
        assert shapes == ([(MasterhubSubscription, {'novel': 'str'})] if report_unknown_fields else [])

    def test_equality(self) -> None:
        a = Masterhub(active_subscriptions=[], available_subscriptions=[])
        b = Masterhub(active_subscriptions=[])
        c = Masterhub(active_subscriptions=[], available_subscriptions=[])

        assert a != b
        assert a == c
