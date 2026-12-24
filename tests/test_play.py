from typing import Dict

from yandex_music import Client, JSONType, Play


class TestPlay:
    from_ = 'fake-from'
    play_id = 'play-1'
    track_id = '12345'
    album_id = '678'
    playlist_id = '100500:3'
    timestamp = '2024-01-02T12:00:00.000Z'
    start_timestamp = '2024-01-01T12:00:00.000Z'
    total_played_seconds = 42.5
    start_position_seconds = 0.5
    end_position_seconds = 43.0
    track_length_seconds = 180.0
    expected_track_length_seconds = 181.0
    add_tracks_to_player_time = '123-1700000000'
    change_reason = 'finish'
    context = 'playlist'
    context_item = '100500:3'
    radio_session_id = 'session-1'
    batch_id = 'batch-1'
    generative_stream_id = 'stream-1'
    navigation_id = 'navigation-1'
    playback_action_id = 'action-1'
    event_id = 'event-1'
    block_id = 'block-1'
    entity_id = 'entity-1'
    alice_session_id = 'alice-1'
    listen_activity = 'BEGIN'
    audio_output_type = 'Speaker'
    audio_output_name = 'Fake speaker'
    audio_auto = 'none'
    max_player_stage = 'full'
    fade_mode = 'crossfade'
    min_track_volume = 0.25
    max_track_volume = 0.75
    meta = 'meta'
    from_cache = False
    seek = False
    pause = False
    smart_preview = False
    is_repeated = False
    is_restored = False
    is_live_playable_index = True
    is_from_pumpkin = False
    is_from_autoflow = False
    is_from_offline_wave = False
    utm_campaign = 'campaign'
    utm_medium = 'medium'
    utm_source = 'source'
    utm_term = 'term'
    yclid = 'yclid-1'

    def test_expected_values(self, play: Play) -> None:
        assert play.from_ == self.from_
        assert play.play_id == self.play_id
        assert play.track_id == self.track_id
        assert play.album_id == self.album_id
        assert play.playlist_id == self.playlist_id
        assert play.timestamp == self.timestamp
        assert play.start_timestamp == self.start_timestamp
        assert play.total_played_seconds == self.total_played_seconds
        assert play.start_position_seconds == self.start_position_seconds
        assert play.end_position_seconds == self.end_position_seconds
        assert play.track_length_seconds == self.track_length_seconds
        assert play.expected_track_length_seconds == self.expected_track_length_seconds
        assert play.add_tracks_to_player_time == self.add_tracks_to_player_time
        assert play.change_reason == self.change_reason
        assert play.context == self.context
        assert play.context_item == self.context_item
        assert play.radio_session_id == self.radio_session_id
        assert play.batch_id == self.batch_id
        assert play.generative_stream_id == self.generative_stream_id
        assert play.navigation_id == self.navigation_id
        assert play.playback_action_id == self.playback_action_id
        assert play.event_id == self.event_id
        assert play.block_id == self.block_id
        assert play.entity_id == self.entity_id
        assert play.alice_session_id == self.alice_session_id
        assert play.listen_activity == self.listen_activity
        assert play.audio_output_type == self.audio_output_type
        assert play.audio_output_name == self.audio_output_name
        assert play.audio_auto == self.audio_auto
        assert play.max_player_stage == self.max_player_stage
        assert play.fade_mode == self.fade_mode
        assert play.min_track_volume == self.min_track_volume
        assert play.max_track_volume == self.max_track_volume
        assert play.meta == self.meta
        assert play.from_cache is self.from_cache
        assert play.seek is self.seek
        assert play.pause is self.pause
        assert play.smart_preview is self.smart_preview
        assert play.is_repeated is self.is_repeated
        assert play.is_restored is self.is_restored
        assert play.is_live_playable_index is self.is_live_playable_index
        assert play.is_from_pumpkin is self.is_from_pumpkin
        assert play.is_from_autoflow is self.is_from_autoflow
        assert play.is_from_offline_wave is self.is_from_offline_wave
        assert play.utm_campaign == self.utm_campaign
        assert play.utm_medium == self.utm_medium
        assert play.utm_source == self.utm_source
        assert play.utm_term == self.utm_term
        assert play.yclid == self.yclid

    def test_de_json_none(self, client: Client) -> None:
        assert Play.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert Play.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'from': self.from_,
            'playId': self.play_id,
            'trackId': self.track_id,
            'albumId': self.album_id,
            'playlistId': self.playlist_id,
            'timestamp': self.timestamp,
            'startTimestamp': self.start_timestamp,
            'totalPlayedSeconds': self.total_played_seconds,
            'startPositionSeconds': self.start_position_seconds,
            'endPositionSeconds': self.end_position_seconds,
            'trackLengthSeconds': self.track_length_seconds,
            'expectedTrackLengthSeconds': self.expected_track_length_seconds,
            'addTracksToPlayerTime': self.add_tracks_to_player_time,
            'changeReason': self.change_reason,
            'context': self.context,
            'contextItem': self.context_item,
            'radioSessionId': self.radio_session_id,
            'batchId': self.batch_id,
            'generativeStreamId': self.generative_stream_id,
            'navigationId': self.navigation_id,
            'playbackActionId': self.playback_action_id,
            'eventId': self.event_id,
            'blockId': self.block_id,
            'entityId': self.entity_id,
            'aliceSessionId': self.alice_session_id,
            'listenActivity': self.listen_activity,
            'audioOutputType': self.audio_output_type,
            'audioOutputName': self.audio_output_name,
            'audioAuto': self.audio_auto,
            'maxPlayerStage': self.max_player_stage,
            'fadeMode': self.fade_mode,
            'minTrackVolume': self.min_track_volume,
            'maxTrackVolume': self.max_track_volume,
            'meta': self.meta,
            'fromCache': self.from_cache,
            'seek': self.seek,
            'pause': self.pause,
            'smartPreview': self.smart_preview,
            'isRepeated': self.is_repeated,
            'isRestored': self.is_restored,
            'isLivePlayableIndex': self.is_live_playable_index,
            'isFromPumpkin': self.is_from_pumpkin,
            'isFromAutoflow': self.is_from_autoflow,
            'isFromOfflineWave': self.is_from_offline_wave,
            'utmCampaign': self.utm_campaign,
            'utmMedium': self.utm_medium,
            'utmSource': self.utm_source,
            'utmTerm': self.utm_term,
            'yclid': self.yclid,
        }

        result = Play.de_json(json_dict, client)

        assert result is not None
        assert result.from_ == self.from_
        assert result.play_id == self.play_id
        assert result.track_id == self.track_id
        assert result.album_id == self.album_id
        assert result.playlist_id == self.playlist_id
        assert result.timestamp == self.timestamp
        assert result.start_timestamp == self.start_timestamp
        assert result.total_played_seconds == self.total_played_seconds
        assert result.start_position_seconds == self.start_position_seconds
        assert result.end_position_seconds == self.end_position_seconds
        assert result.track_length_seconds == self.track_length_seconds
        assert result.expected_track_length_seconds == self.expected_track_length_seconds
        assert result.add_tracks_to_player_time == self.add_tracks_to_player_time
        assert result.change_reason == self.change_reason
        assert result.context == self.context
        assert result.context_item == self.context_item
        assert result.radio_session_id == self.radio_session_id
        assert result.batch_id == self.batch_id
        assert result.generative_stream_id == self.generative_stream_id
        assert result.navigation_id == self.navigation_id
        assert result.playback_action_id == self.playback_action_id
        assert result.event_id == self.event_id
        assert result.block_id == self.block_id
        assert result.entity_id == self.entity_id
        assert result.alice_session_id == self.alice_session_id
        assert result.listen_activity == self.listen_activity
        assert result.audio_output_type == self.audio_output_type
        assert result.audio_output_name == self.audio_output_name
        assert result.audio_auto == self.audio_auto
        assert result.max_player_stage == self.max_player_stage
        assert result.fade_mode == self.fade_mode
        assert result.min_track_volume == self.min_track_volume
        assert result.max_track_volume == self.max_track_volume
        assert result.meta == self.meta
        assert result.from_cache is self.from_cache
        assert result.seek is self.seek
        assert result.pause is self.pause
        assert result.smart_preview is self.smart_preview
        assert result.is_repeated is self.is_repeated
        assert result.is_restored is self.is_restored
        assert result.is_live_playable_index is self.is_live_playable_index
        assert result.is_from_pumpkin is self.is_from_pumpkin
        assert result.is_from_autoflow is self.is_from_autoflow
        assert result.is_from_offline_wave is self.is_from_offline_wave
        assert result.utm_campaign == self.utm_campaign
        assert result.utm_medium == self.utm_medium
        assert result.utm_source == self.utm_source
        assert result.utm_term == self.utm_term
        assert result.yclid == self.yclid

    def test_equality(self) -> None:
        a = Play(
            from_=self.from_,
            play_id=self.play_id,
            track_id=self.track_id,
            timestamp=self.timestamp,
            total_played_seconds=self.total_played_seconds,
        )
        b = Play(
            from_=self.from_,
            play_id='other',
            track_id=self.track_id,
            timestamp=self.timestamp,
            total_played_seconds=self.total_played_seconds,
        )
        c = Play(
            from_=self.from_,
            play_id=self.play_id,
            track_id=self.track_id,
            timestamp=self.timestamp,
            total_played_seconds=self.total_played_seconds,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
