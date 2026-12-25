from typing import Dict

from yandex_music import Client, JSONType, WizardStatus


class TestWizardStatus:
    need_to_pass_wizard = True
    need_to_pass_on_relogin = False
    need_to_pass_on_tabs = True

    def test_expected_values(self, wizard_status: WizardStatus) -> None:
        assert wizard_status.need_to_pass_wizard is self.need_to_pass_wizard
        assert wizard_status.need_to_pass_on_relogin is self.need_to_pass_on_relogin
        assert wizard_status.need_to_pass_on_tabs is self.need_to_pass_on_tabs

    def test_de_json_none(self, client: Client) -> None:
        assert WizardStatus.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardStatus.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'needToPassWizard': self.need_to_pass_wizard,
            'needToPassOnRelogin': self.need_to_pass_on_relogin,
            'needToPassOnTabs': self.need_to_pass_on_tabs,
        }

        result = WizardStatus.de_json(json_dict, client)

        assert result is not None
        assert result.need_to_pass_wizard is self.need_to_pass_wizard
        assert result.need_to_pass_on_relogin is self.need_to_pass_on_relogin
        assert result.need_to_pass_on_tabs is self.need_to_pass_on_tabs

    def test_equality(self) -> None:
        a = WizardStatus(
            need_to_pass_wizard=self.need_to_pass_wizard,
            need_to_pass_on_relogin=self.need_to_pass_on_relogin,
            need_to_pass_on_tabs=self.need_to_pass_on_tabs,
        )
        b = WizardStatus(
            need_to_pass_wizard=not self.need_to_pass_wizard,
            need_to_pass_on_relogin=self.need_to_pass_on_relogin,
            need_to_pass_on_tabs=self.need_to_pass_on_tabs,
        )
        c = WizardStatus(
            need_to_pass_wizard=self.need_to_pass_wizard,
            need_to_pass_on_relogin=self.need_to_pass_on_relogin,
            need_to_pass_on_tabs=self.need_to_pass_on_tabs,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
