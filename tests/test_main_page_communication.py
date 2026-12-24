from typing import Dict

from yandex_music import Client, JSONType, MainPageAction, MainPageCommunication, MainPageCover, MainPageLabel


class TestMainPageCommunication:
    def test_expected_values(
        self,
        main_page_communication: MainPageCommunication,
        main_page_cover: MainPageCover,
        main_page_label: MainPageLabel,
        main_page_action: MainPageAction,
    ) -> None:
        assert main_page_communication.cover == main_page_cover
        assert main_page_communication.label == main_page_label
        assert main_page_communication.action == main_page_action

    def test_de_json_none(self, client: Client) -> None:
        assert MainPageCommunication.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert MainPageCommunication.de_list([], client) == []

    def test_de_json_required(self, client: Client, main_page_cover: MainPageCover) -> None:
        json_dict: Dict[str, JSONType] = {'cover': main_page_cover.to_dict()}

        result = MainPageCommunication.de_json(json_dict, client)

        assert result is not None
        assert result.cover == main_page_cover

    def test_de_json_all(
        self,
        client: Client,
        main_page_cover: MainPageCover,
        main_page_label: MainPageLabel,
        main_page_action: MainPageAction,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'cover': main_page_cover.to_dict(),
            'label': main_page_label.to_dict(),
            'action': main_page_action.to_dict(),
        }

        result = MainPageCommunication.de_json(json_dict, client)

        assert result is not None
        assert result.cover == main_page_cover
        assert result.label == main_page_label
        assert result.action == main_page_action

    def test_equality(
        self, main_page_cover: MainPageCover, main_page_label: MainPageLabel, main_page_action: MainPageAction
    ) -> None:
        a = MainPageCommunication(cover=main_page_cover, label=main_page_label, action=main_page_action)
        b = MainPageCommunication(cover=None, label=main_page_label, action=main_page_action)
        c = MainPageCommunication(cover=main_page_cover, label=main_page_label, action=main_page_action)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
