from yandex_music import Client, Disclaimer, DisclaimerInfo, ForeignAgent


class TestDisclaimerModal:
    def test_default(self, foreign_agent: ForeignAgent) -> None:
        assert Disclaimer(foreign_agent).modal is None

    def test_positional_order(self, foreign_agent: ForeignAgent, disclaimer_info: DisclaimerInfo) -> None:
        disclaimer = Disclaimer(foreign_agent, disclaimer_info)

        assert disclaimer.foreign_agent == foreign_agent
        assert disclaimer.modal == disclaimer_info

    def test_de_json(self, client: Client, disclaimer_info: DisclaimerInfo) -> None:
        disclaimer = Disclaimer.de_json({'modal': disclaimer_info.to_dict()}, client)
        assert disclaimer is not None

        assert disclaimer.foreign_agent is None
        assert isinstance(disclaimer.modal, DisclaimerInfo)
        assert disclaimer.modal.reason == disclaimer_info.reason
        assert disclaimer.modal.details == disclaimer_info.details

    def test_equality(self, disclaimer_info: DisclaimerInfo) -> None:
        a = Disclaimer(modal=disclaimer_info)
        b = Disclaimer(modal=DisclaimerInfo(id='other'))
        c = Disclaimer(modal=disclaimer_info)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
