from typing import Dict

from yandex_music import Client, DynamicPageTriggerMeta, JSONType


class TestDynamicPageTriggerMeta:
    notification_id = 'fullscreen'
    ui_type = 'test_ui'
    has_tab_dot = True
    show_after = 1000
    show_before = 2000
    my_vibe_launch_communication_delay_ms = '500'
    is_one_time_communication = True
    mission_control: Dict[str, JSONType] = {'source': 'test_source'}

    def test_expected_values(self, dynamic_page_trigger_meta: DynamicPageTriggerMeta) -> None:
        assert dynamic_page_trigger_meta.notification_id == self.notification_id
        assert dynamic_page_trigger_meta.ui_type == self.ui_type
        assert dynamic_page_trigger_meta.has_tab_dot is True
        assert dynamic_page_trigger_meta.show_after == self.show_after
        assert dynamic_page_trigger_meta.show_before == self.show_before
        assert (
            dynamic_page_trigger_meta.my_vibe_launch_communication_delay_ms
            == self.my_vibe_launch_communication_delay_ms
        )
        assert dynamic_page_trigger_meta.is_one_time_communication is True
        assert dynamic_page_trigger_meta.mission_control == self.mission_control

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageTriggerMeta.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageTriggerMeta.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'notificationId': self.notification_id}

        result = DynamicPageTriggerMeta.de_json(json_dict, client)

        assert result is not None
        assert result.notification_id == self.notification_id

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'notificationId': self.notification_id,
            'ui_type': self.ui_type,
            'has_tab_dot': self.has_tab_dot,
            'showAfter': self.show_after,
            'showBefore': self.show_before,
            'my_vibe_launch_communication_delay_ms': self.my_vibe_launch_communication_delay_ms,
            'is_one_time_communication': self.is_one_time_communication,
            'mission_control': self.mission_control,
        }

        result = DynamicPageTriggerMeta.de_json(json_dict, client)

        assert result is not None
        assert result.notification_id == self.notification_id
        assert result.ui_type == self.ui_type
        assert result.has_tab_dot is True
        assert result.show_after == self.show_after
        assert result.show_before == self.show_before
        assert result.my_vibe_launch_communication_delay_ms == self.my_vibe_launch_communication_delay_ms
        assert result.is_one_time_communication is True
        assert result.mission_control == self.mission_control

    def test_equality(self) -> None:
        a = DynamicPageTriggerMeta(notification_id=self.notification_id, ui_type=self.ui_type)
        b = DynamicPageTriggerMeta(notification_id='other', ui_type=self.ui_type)
        c = DynamicPageTriggerMeta(notification_id=self.notification_id, ui_type=self.ui_type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
