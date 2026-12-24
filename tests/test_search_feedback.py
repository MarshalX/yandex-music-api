from typing import Dict

from yandex_music import Client, JSONType, SearchFeedback


class TestSearchFeedback:
    search_request_id = 'request-1'
    query = 'рок'
    entity_id = 'track:12345'
    click_type = 'play'
    timestamp = '2024-01-01T12:00:00.000Z'
    client_now = '2024-01-02T12:00:00.000Z'
    page = 0
    position = 1
    absolute_position = 4
    block_type = 'track'
    block_position = 2
    absolute_block_position = 3
    client_search_context = 'main'
    search_type = 'mixed'
    corrected_query = 'рок'

    def test_expected_values(self, search_feedback: SearchFeedback) -> None:
        assert search_feedback.search_request_id == self.search_request_id
        assert search_feedback.query == self.query
        assert search_feedback.entity_id == self.entity_id
        assert search_feedback.click_type == self.click_type
        assert search_feedback.timestamp == self.timestamp
        assert search_feedback.client_now == self.client_now
        assert search_feedback.page == self.page
        assert search_feedback.position == self.position
        assert search_feedback.absolute_position == self.absolute_position
        assert search_feedback.block_type == self.block_type
        assert search_feedback.block_position == self.block_position
        assert search_feedback.absolute_block_position == self.absolute_block_position
        assert search_feedback.client_search_context == self.client_search_context
        assert search_feedback.search_type == self.search_type
        assert search_feedback.corrected_query == self.corrected_query

    def test_de_json_none(self, client: Client) -> None:
        assert SearchFeedback.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchFeedback.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'searchRequestId': self.search_request_id,
            'query': self.query,
            'entityId': self.entity_id,
            'clickType': self.click_type,
            'timestamp': self.timestamp,
            'clientNow': self.client_now,
            'page': self.page,
            'position': self.position,
            'absolutePosition': self.absolute_position,
            'blockType': self.block_type,
            'blockPosition': self.block_position,
            'absoluteBlockPosition': self.absolute_block_position,
            'clientSearchContext': self.client_search_context,
            'searchType': self.search_type,
            'correctedQuery': self.corrected_query,
        }

        result = SearchFeedback.de_json(json_dict, client)

        assert result is not None
        assert result.search_request_id == self.search_request_id
        assert result.query == self.query
        assert result.entity_id == self.entity_id
        assert result.click_type == self.click_type
        assert result.timestamp == self.timestamp
        assert result.client_now == self.client_now
        assert result.page == self.page
        assert result.position == self.position
        assert result.absolute_position == self.absolute_position
        assert result.block_type == self.block_type
        assert result.block_position == self.block_position
        assert result.absolute_block_position == self.absolute_block_position
        assert result.client_search_context == self.client_search_context
        assert result.search_type == self.search_type
        assert result.corrected_query == self.corrected_query

    def test_equality(self) -> None:
        a = SearchFeedback(
            search_request_id=self.search_request_id,
            entity_id=self.entity_id,
            click_type=self.click_type,
            timestamp=self.timestamp,
        )
        b = SearchFeedback(
            search_request_id='other', entity_id=self.entity_id, click_type=self.click_type, timestamp=self.timestamp
        )
        c = SearchFeedback(
            search_request_id=self.search_request_id,
            entity_id=self.entity_id,
            click_type=self.click_type,
            timestamp=self.timestamp,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
