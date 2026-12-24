import asyncio
from typing import Dict, Tuple
from unittest.mock import AsyncMock, MagicMock

from yandex_music import (
    ClientAsync,
    DynamicPageAnchor,
    DynamicPageScreen,
    DynamicPageTriggers,
    JSONType,
    MainPageCommunication,
    MainPageLabel,
    PromoCodeActivation,
    SplashScreen,
)

BASE = 'https://api.music.yandex.net/dynamic-pages'
TRIGGERS_JSON: Dict[str, JSONType] = {'triggers': [{'anchorId': 'anchor_1', 'triggers': []}]}
TRIGGERS = DynamicPageTriggers(triggers=[DynamicPageAnchor(anchor_id='anchor_1', triggers=[])])


def _make_client(http_method: str, result: object) -> Tuple[ClientAsync, AsyncMock]:
    send = AsyncMock(return_value=result)
    client = ClientAsync()
    client._request = MagicMock(**{http_method: send})
    return client, send


class TestDynamicPagesMethods:
    def test_main_page_communication(self) -> None:
        client, get = _make_client('get', {'label': {'text': 'Тест'}})

        result = asyncio.run(client.dynamic_pages_main_page_communication())

        assert result == MainPageCommunication(label=MainPageLabel(text='Тест'))
        get.assert_awaited_once_with(f'{BASE}/main-page-communication')

    def test_splash(self) -> None:
        client, get = _make_client('get', {'screenId': 'screen_1'})

        assert asyncio.run(client.dynamic_pages_splash()) == SplashScreen(screen_id='screen_1')
        get.assert_awaited_once_with(f'{BASE}/splash')

    def test_splash_empty(self) -> None:
        client, _ = _make_client('get', None)

        assert asyncio.run(client.dynamic_pages_splash()) is None

    def test_screen(self) -> None:
        client, get = _make_client('get', {'layout': 'test_layout'})

        assert asyncio.run(client.dynamic_pages_screen('screen_1')) == DynamicPageScreen(layout='test_layout')
        get.assert_awaited_once_with(f'{BASE}/div-screens/screen_1')

    def test_trigger(self) -> None:
        client, get = _make_client('get', TRIGGERS_JSON)

        assert asyncio.run(client.dynamic_pages_trigger('anchor_1')) == TRIGGERS
        get.assert_awaited_once_with(f'{BASE}/trigger/polling/anchor_1')

    def test_triggers(self) -> None:
        client, post = _make_client('post', TRIGGERS_JSON)

        assert asyncio.run(client.dynamic_pages_triggers(['anchor_1'])) == TRIGGERS
        post.assert_awaited_once_with(f'{BASE}/trigger/polling', json={'anchorIds': ['anchor_1']})

    def test_triggers_v2(self) -> None:
        client, post = _make_client('post', TRIGGERS_JSON)

        assert asyncio.run(client.dynamic_pages_triggers_v2(['anchor_1'])) == TRIGGERS
        post.assert_awaited_once_with(f'{BASE}/v2/trigger/polling', json={'anchorIds': ['anchor_1']})

    def test_triggers_v3(self) -> None:
        client, post = _make_client('post', TRIGGERS_JSON)

        assert asyncio.run(client.dynamic_pages_triggers_v3(['anchor_1'], {'test': ['value']})) == TRIGGERS
        body = {'anchorIds': ['anchor_1'], 'targetDomain': {'test': ['value']}}
        post.assert_awaited_once_with(f'{BASE}/v3/trigger/polling', json=body)

    def test_trigger_shown(self) -> None:
        client, post = _make_client('post', None)

        assert asyncio.run(client.dynamic_pages_trigger_shown(['anchor_1'], 'screen_1')) is True
        body = {'anchorIds': ['anchor_1'], 'screenId': 'screen_1'}
        post.assert_awaited_once_with(f'{BASE}/trigger/shown', json=body)

    def test_trigger_shown_v2(self) -> None:
        client, post = _make_client('post', TRIGGERS_JSON)

        result = asyncio.run(client.dynamic_pages_trigger_shown_v2(['anchor_1'], 'token_1'))

        assert result == TRIGGERS
        body = {'anchorIds': ['anchor_1'], 'feedbackToken': 'token_1'}
        post.assert_awaited_once_with(f'{BASE}/v2/trigger/shown', json=body)

    def test_trigger_shown_v2_empty_body(self) -> None:
        client, _ = _make_client('post', None)

        assert asyncio.run(client.dynamic_pages_trigger_shown_v2(['anchor_1'], 'token_1')) is None

    def test_trigger_shown_v3(self) -> None:
        client, post = _make_client('post', None)

        assert asyncio.run(client.dynamic_pages_trigger_shown_v3('token_1')) is True
        post.assert_awaited_once_with(f'{BASE}/v3/trigger/shown', json={'feedbackToken': 'token_1'}, allow_empty=True)

    def test_trigger_action(self) -> None:
        client, post = _make_client('post', None)

        assert asyncio.run(client.dynamic_pages_trigger_action(['anchor_1'], 'screen_1', 'action_1')) is True
        body = {'anchorIds': ['anchor_1'], 'screenId': 'screen_1', 'actionId': 'action_1'}
        post.assert_awaited_once_with(f'{BASE}/trigger/action', json=body)

    def test_trigger_action_v2(self) -> None:
        client, post = _make_client('post', TRIGGERS_JSON)

        result = asyncio.run(client.dynamic_pages_trigger_action_v2(['anchor_1'], 'action_1', 'token_1'))

        assert result == TRIGGERS
        body = {'anchorIds': ['anchor_1'], 'actionId': 'action_1', 'feedbackToken': 'token_1'}
        post.assert_awaited_once_with(f'{BASE}/v2/trigger/action', json=body)

    def test_trigger_action_v2_empty_body(self) -> None:
        client, _ = _make_client('post', None)

        assert asyncio.run(client.dynamic_pages_trigger_action_v2(['anchor_1'], 'action_1', 'token_1')) is None

    def test_trigger_action_v3(self) -> None:
        client, post = _make_client('post', None)

        assert asyncio.run(client.dynamic_pages_trigger_action_v3('action_1', 'token_1')) is True
        body = {'actionId': 'action_1', 'feedbackToken': 'token_1'}
        post.assert_awaited_once_with(f'{BASE}/v3/trigger/action', json=body, allow_empty=True)

    def test_promo_code_status(self) -> None:
        client, post = _make_client('post', {'variantTag': 'variant_1', 'status': 'COMPLETED'})

        result = asyncio.run(client.dynamic_pages_promo_code_status('variant_1'))

        assert result == PromoCodeActivation(variant_tag='variant_1', status='COMPLETED')
        post.assert_awaited_once_with(f'{BASE}/promocodes/status', json={'variantTag': 'variant_1'})

    def test_promo_code_consume(self) -> None:
        client, post = _make_client('post', {'variantTag': 'variant_1', 'status': 'IN_PROGRESS'})

        result = asyncio.run(client.dynamic_pages_promo_code_consume('session_1'))

        assert result == PromoCodeActivation(variant_tag='variant_1', status='IN_PROGRESS')
        post.assert_awaited_once_with(f'{BASE}/promocodes/consume', json={'sessionId': 'session_1'})
