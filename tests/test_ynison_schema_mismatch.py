"""Отчёты о полях сервера, которых нет в моделях Ynison."""

import json
import logging
import time
from typing import Dict, Iterator, List, Optional, Tuple, Type, Union

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music import JSONType
from yandex_music.utils import schema_mismatch
from yandex_music.utils.schema_mismatch import SchemaMismatch, SchemaMismatchHandler, reset_reported
from yandex_music.ynison import YnisonClient, YnisonClientAsync
from yandex_music.ynison._protocol.json_object import is_object
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison.models import v2, ynison_redirect, ynison_state
from yandex_music.ynison.models._unknown_fields import collect_unknown_fields, hide_values

from .test_ynison_frames import V1_RESPONSES, V2_RESPONSES, Frame
from .ynison_drivers import AsyncDriver, Driver, SyncDriver
from .ynison_fake_server import FakeYnisonServer, make_state, send_frames_then_wait, wait_until
from .ynison_fake_server_v2 import FakeYnisonServerV2, make_v2_state

SECRET = 'secret-value'
DEVICE_KEY = 'a1b2c3d4e5f6'
NOVEL: Dict[str, JSONType] = {'title': SECRET, 'byDevice': {DEVICE_KEY: {'count': 777}}}
NOVEL_SHAPE = '{title: str, by_device: {{id}: {count: int}}}'
V1_SERVICE = 'WebSocket /ynison_state.YnisonStateService/PutYnisonState'
V2_SERVICE = 'WebSocket /ynison_state.v2.YnisonStateService/PutYnisonState'

ModelClass = Type[Union[ynison_state.YnisonMessage, v2.YnisonV2Message]]


@pytest.fixture(autouse=True)
def clean_reported() -> Iterator[None]:
    reset_reported()
    yield
    reset_reported()


def get_nested(frame: Dict[str, object], *path: str) -> Dict[str, object]:
    for name in path:
        nested = frame[name]
        assert is_object(nested)
        frame = nested

    return frame


def make_v1_frame(has_novel: bool = True) -> str:
    frame = make_state().to_dict()
    if has_novel:
        get_nested(frame, 'playerState', 'status')['novelField'] = NOVEL

    return json.dumps(frame)


def make_v2_frame(has_novel: bool = True) -> str:
    frame: Dict[str, object] = dict(v2.PutYnisonStateResponse(full_state=make_v2_state()).to_dict())
    if has_novel:
        get_nested(frame, 'full_state', 'player_state', 'state', 'playing_status')['novelField'] = NOVEL

    return json.dumps(frame)


def make_driver(
    kind: str,
    server: FakeYnisonServer,
    protocol: ProtocolName,
    handler: Optional[SchemaMismatchHandler],
    is_enabled: bool = True,
) -> Driver:
    if kind == 'sync':
        client = YnisonClient('token', protocol=protocol, report_unknown_fields=is_enabled, on_schema_mismatch=handler)

        return SyncDriver(server.patch_client(client))

    async_client = YnisonClientAsync(
        'token', protocol=protocol, report_unknown_fields=is_enabled, on_schema_mismatch=handler
    )

    return AsyncDriver(server.patch_client(async_client))


def open_server(protocol: ProtocolName, *frames: str) -> FakeYnisonServer:
    if protocol == 'v2':
        return FakeYnisonServerV2(send_frames_then_wait(*frames))

    server = FakeYnisonServer()
    server.default_state_script = send_frames_then_wait(*frames)

    return server


@pytest.fixture(params=['sync', 'async'])
def kind(request: pytest.FixtureRequest) -> str:
    return str(request.param)


@pytest.fixture(params=['v1', 'v2'])
def protocol(request: pytest.FixtureRequest) -> ProtocolName:
    return 'v2' if request.param == 'v2' else 'v1'


def make_frame(protocol: ProtocolName, has_novel: bool = True) -> str:
    return make_v2_frame(has_novel) if protocol == 'v2' else make_v1_frame(has_novel)


class TestClient:
    def test_nested_field_is_reported_once(self, kind: str, protocol: ProtocolName) -> None:
        reports: List[SchemaMismatch] = []
        frame = make_frame(protocol)
        updates: List[object] = []
        server = open_server(protocol, frame, frame, frame)
        driver = make_driver(kind, server, protocol, reports.append)
        _ = driver.client.on_playback(updates.append)
        try:
            driver.start()
            wait_until(lambda: len(reports) > 0)
            time.sleep(0.2)
        finally:
            driver.close()
            server.close()

        model: ModelClass = v2.PlayingStatus if protocol == 'v2' else ynison_state.PlayingStatus
        assert [(item.model, item.unknown_fields, item.missing_fields) for item in reports] == [
            (model, {'novel_field'}, frozenset())
        ]
        assert reports[0].endpoint == (V2_SERVICE if protocol == 'v2' else V1_SERVICE)
        assert reports[0].unknown_field_shapes == {'novel_field': NOVEL_SHAPE}
        for text in (SECRET, DEVICE_KEY, '777'):
            assert text not in reports[0].describe()
            assert text not in reports[0].issue_url()

    @pytest.mark.parametrize(('is_enabled', 'has_novel'), [(True, False), (False, True)])
    def test_silent(
        self, kind: str, protocol: ProtocolName, is_enabled: bool, has_novel: bool, caplog: pytest.LogCaptureFixture
    ) -> None:
        server = open_server(protocol, make_frame(protocol, has_novel))
        driver = make_driver(kind, server, protocol, None, is_enabled)
        try:
            with caplog.at_level(logging.WARNING, logger=schema_mismatch.__name__):
                driver.start()
                time.sleep(0.2)
        finally:
            driver.close()
            server.close()

        assert [item for item in caplog.records if item.name == schema_mismatch.__name__] == []

    def test_log_without_handler(self, kind: str, protocol: ProtocolName, caplog: pytest.LogCaptureFixture) -> None:
        server = open_server(protocol, make_frame(protocol))
        driver = make_driver(kind, server, protocol, None)
        try:
            with caplog.at_level(logging.WARNING, logger=schema_mismatch.__name__):
                driver.start()
                wait_until(lambda: 'novel_field' in caplog.text)
        finally:
            driver.close()
            server.close()

        assert SECRET not in caplog.text

    def test_redirect_is_reported(self, kind: str, protocol: ProtocolName) -> None:
        reports: List[SchemaMismatch] = []
        server = open_server(protocol, make_frame(protocol, has_novel=False))
        server.redirect_frames.append(json.dumps({**json.loads(server.redirect_json()), 'novelTicket': SECRET}))
        driver = make_driver(kind, server, protocol, reports.append)
        try:
            driver.start()
            wait_until(lambda: len(reports) > 0)
        finally:
            driver.close()
            server.close()

        assert [(item.model, item.unknown_field_shapes, item.endpoint) for item in reports] == [
            (
                ynison_redirect.RedirectResponse,
                {'novel_ticket': 'str'},
                'WebSocket /redirector.YnisonRedirectService/GetRedirectToYnison',
            )
        ]

    def test_broken_handler_keeps_connection(self, kind: str, protocol: ProtocolName) -> None:
        calls: List[SchemaMismatch] = []
        errors: List[Exception] = []

        def fail(mismatch: SchemaMismatch) -> None:
            calls.append(mismatch)
            raise RuntimeError('fake')

        server = open_server(protocol, make_frame(protocol))
        driver = make_driver(kind, server, protocol, fail)
        _ = driver.client.on_error(errors.append)
        try:
            driver.start()
            wait_until(lambda: len(calls) > 0)
            time.sleep(0.1)
            assert driver.client.playback_state.current_item is not None
            assert server.redirect_count == 1
        finally:
            driver.close()
            server.close()

        assert errors == []


class TestCollecting:
    def test_same_fields_are_merged(self) -> None:
        with collect_unknown_fields() as found:
            _ = v2.FullState.from_dict({'devices': [{'novel': 1}, {'novel': 2}, {'other': 3}]})
            _ = ynison_state.PutYnisonStateResponse().from_dict({'devices': [{'novel': 1}, {'novel': 2}]})

        assert set(found) == {
            (v2.Device, frozenset({'novel'})),
            (v2.Device, frozenset({'other'})),
            (ynison_state.Device, frozenset({'novel'})),
        }

    def test_unknown_enum_value_is_not_a_field(self) -> None:
        with collect_unknown_fields() as found:
            _ = v2.DeviceInfo.from_dict({'type': 'FAKE_FRIDGE'})
            _ = ynison_state.DeviceInfo().from_dict({'type': 'FAKE_FRIDGE'})

        assert found == {}

    def test_redirect(self) -> None:
        with collect_unknown_fields() as found:
            _ = ynison_redirect.RedirectResponse().from_dict({'keep_alive_params': {'novel': 1}})

        assert set(found) == {(ynison_redirect.KeepAliveParams, frozenset({'novel'}))}

    def test_fields_return_to_server(self) -> None:
        with collect_unknown_fields():
            first = v2.PlayingStatus.from_dict({'novel': NOVEL})
            second = ynison_state.PlayingStatus().from_dict({'novel': NOVEL})

        assert first.to_dict()['novel'] == NOVEL
        assert second.to_dict()['novel'] == NOVEL

    def test_example_frames_are_known(self) -> None:
        frames: List[Tuple[ModelClass, List[Frame]]] = [
            (ynison_state.PutYnisonStateResponse, V1_RESPONSES),
            (v2.PutYnisonStateResponse, V2_RESPONSES),
        ]
        with collect_unknown_fields() as found:
            for model, items in frames:
                for item in items:
                    _ = model().from_dict(item)

        assert len(V1_RESPONSES) > 0
        assert len(V2_RESPONSES) > 0
        assert found == {}


@pytest.mark.parametrize(
    ('values', 'expected'),
    [
        ({'novelField': SECRET}, {'novel_field': ''}),
        (
            {'v2State': 5, 'flag': True, 'rate': 1.5, 'nothing': None},
            {'v2_state': 0, 'flag': False, 'rate': 0.0, 'nothing': None},
        ),
        ({'items': [SECRET, 7], 'empty': []}, {'items': ['', 0], 'empty': []}),
        ({'map': {'L00ABC': 1, DEVICE_KEY: 2, '12:34': 3}}, {'map': {'0': 0, '1': 0, '2': 0}}),
        ({DEVICE_KEY: 1}, {'{id}': 0}),
    ],
)
def test_hide_values(values: Dict[str, object], expected: Dict[str, object]) -> None:
    assert hide_values(values) == expected


def test_hide_values_depth() -> None:
    value: Dict[str, object] = {}
    for _ in range(5000):
        value = {'nested': value}

    assert json.dumps(hide_values(value)).count('nested') < 10
