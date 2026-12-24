from typing import Dict

from yandex_music import Client, JSONType, SearchFilter, SearchMixed, SearchMixedItem


class TestSearchMixed:
    search_request_id = 'request-1'
    text = 'рок'
    last_page = False
    per_page = 36
    misspell_corrected = True
    misspell_result = 'рок'
    misspell_original = 'рокк'
    response_type = 'mixed'

    def test_expected_values(
        self, search_mixed: SearchMixed, search_mixed_item: SearchMixedItem, search_filter: SearchFilter
    ) -> None:
        assert search_mixed.search_request_id == self.search_request_id
        assert search_mixed.text == self.text
        assert search_mixed.results == [search_mixed_item]
        assert search_mixed.best_results == [search_mixed_item]
        assert search_mixed.q2v_results == [search_mixed_item]
        assert search_mixed.filters == [search_filter]
        assert search_mixed.last_page is self.last_page
        assert search_mixed.per_page == self.per_page
        assert search_mixed.misspell_corrected is self.misspell_corrected
        assert search_mixed.misspell_result == self.misspell_result
        assert search_mixed.misspell_original == self.misspell_original
        assert search_mixed.response_type == self.response_type

    def test_de_json_none(self, client: Client) -> None:
        assert SearchMixed.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchMixed.de_list([], client) == []

    def test_de_json_all(self, client: Client, search_mixed_item: SearchMixedItem, search_filter: SearchFilter) -> None:
        json_dict: Dict[str, JSONType] = {
            'searchRequestId': self.search_request_id,
            'text': self.text,
            'results': [search_mixed_item.to_dict()],
            'bestResults': [search_mixed_item.to_dict()],
            'q2vResults': [search_mixed_item.to_dict()],
            'filters': [search_filter.to_dict()],
            'lastPage': self.last_page,
            'perPage': self.per_page,
            'misspellCorrected': self.misspell_corrected,
            'misspellResult': self.misspell_result,
            'misspellOriginal': self.misspell_original,
            'responseType': self.response_type,
        }

        result = SearchMixed.de_json(json_dict, client)

        assert result is not None
        assert result.search_request_id == self.search_request_id
        assert result.text == self.text
        assert result.results == [search_mixed_item]
        assert result.best_results == [search_mixed_item]
        assert result.q2v_results == [search_mixed_item]
        assert result.filters == [search_filter]
        assert result.last_page is self.last_page
        assert result.per_page == self.per_page
        assert result.misspell_corrected is self.misspell_corrected
        assert result.misspell_result == self.misspell_result
        assert result.misspell_original == self.misspell_original
        assert result.response_type == self.response_type

    def test_equality(self, search_mixed_item: SearchMixedItem, search_filter: SearchFilter) -> None:
        a = SearchMixed(
            search_request_id=self.search_request_id,
            text=self.text,
            results=[search_mixed_item],
            best_results=[search_mixed_item],
            q2v_results=[search_mixed_item],
            filters=[search_filter],
            last_page=self.last_page,
            per_page=self.per_page,
        )
        b = SearchMixed(
            search_request_id='other',
            text=self.text,
            results=[search_mixed_item],
            best_results=[search_mixed_item],
            q2v_results=[search_mixed_item],
            filters=[search_filter],
            last_page=self.last_page,
            per_page=self.per_page,
        )
        c = SearchMixed(
            search_request_id=self.search_request_id,
            text=self.text,
            results=[search_mixed_item],
            best_results=[search_mixed_item],
            q2v_results=[search_mixed_item],
            filters=[search_filter],
            last_page=self.last_page,
            per_page=self.per_page,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
