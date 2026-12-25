from typing import Dict, List, Optional, Tuple, Union

import pytest

from yandex_music import (
    R128,
    Account,
    AccountAbout,
    Ad,
    AdParams,
    AfterTrackAd,
    AfterTrackAdParams,
    Album,
    AlbumActionButton,
    AlbumChart,
    AlbumChartItem,
    AlbumEvent,
    AlbumRelatedContent,
    AlbumRelatedContentBlock,
    AlbumSimilarEntities,
    AlbumTrailer,
    AlbumTrailerStatus,
    Alert,
    AlertButton,
    Artist,
    ArtistAbout,
    ArtistClipData,
    ArtistClipItem,
    ArtistClips,
    ArtistConcerts,
    ArtistDeprecation,
    ArtistDonationData,
    ArtistDonationGoal,
    ArtistDonationInfo,
    ArtistDonationItem,
    ArtistDonations,
    ArtistEvent,
    ArtistExtraAction,
    ArtistFamiliarCollection,
    ArtistFamiliarWave,
    ArtistFamiliarYou,
    ArtistInfo,
    ArtistLink,
    ArtistLinks,
    ArtistPlayerInfo,
    ArtistSimilar,
    ArtistSkeleton,
    ArtistsPlayerInfo,
    ArtistsWithConcerts,
    ArtistTrailer,
    ArtistTrailerStatus,
    ArtistWithConcerts,
    AutoRenewable,
    Best,
    Block,
    BlockEntity,
    Bookshelf,
    BookshelfBlock,
    BookshelfEntity,
    BookshelfOverview,
    Brand,
    CaseForms,
    Catalogue,
    CatalogueBanner,
    CatalogueBlock,
    CatalogueBlockEntity,
    CatalogueCategory,
    CatalogueMenuItem,
    CatalogueMenuTab,
    CataloguePromotion,
    CatalogueStation,
    CatalogueWidget,
    CategoryAlbums,
    Chart,
    ChartInfo,
    ChartInfoMenu,
    ChartInfoMenuItem,
    ChartItem,
    ChartPosition,
    Client,
    Clip,
    ClipsWillLike,
    CollectionSync,
    CollectionSyncChecksum,
    CollectionSyncError,
    CollectionSyncInfo,
    CollectionSyncItem,
    CollectionSyncPlaylist,
    CollectionSyncPlaylistId,
    CollectionSyncPlaylistRevision,
    CollectionSyncPlaylists,
    CollectionSyncPlaylistsValues,
    CollectionSyncPresaves,
    CollectionSyncPresavesValues,
    CollectionSyncSection,
    CollectionSyncSections,
    CollectionSyncValues,
    CollectionWaveData,
    CollectionWaveItem,
    CollectionWaves,
    CombinedSession,
    CombinedSessionItem,
    CombinedSessionLanding,
    CombinedSessionQueueItem,
    Concert,
    ConcertCashback,
    ConcertDescription,
    ConcertDetails,
    ConcertEventInfo,
    ConcertFeed,
    ConcertFeedItem,
    ConcertFeedItemData,
    ConcertInfo,
    ConcertLocation,
    ConcertLocations,
    ConcertMinPrice,
    ConcertSkeleton,
    ConcertTabConfig,
    ConcertTabConfigData,
    ConcertTabRange,
    ContentRestrictions,
    Contest,
    Context,
    ContinueListen,
    ContinueListenItem,
    ContinueListenItemData,
    ContinueListenShelf,
    Counts,
    Cover,
    CoverDerivedColors,
    Credit,
    Credits,
    CustomWave,
    Day,
    Deactivation,
    Deprecation,
    Description,
    DeviceCode,
    Disclaimer,
    DisclaimerDetails,
    DisclaimerInfo,
    DiscreteScale,
    DivLayout,
    DynamicPageAction,
    DynamicPageAnchor,
    DynamicPageButton,
    DynamicPageContent,
    DynamicPageScreen,
    DynamicPageTrigger,
    DynamicPageTriggerMeta,
    DynamicPageTriggers,
    EditorialAlbums,
    EditorialPlaylists,
    Enum,
    Event,
    ExperimentDetail,
    ExperimentDetailValue,
    ExperimentsDetails,
    ExternalStreamingLink,
    ExternalStreamingLinks,
    ExternalStreamingService,
    Fade,
    FamilyInviteInfo,
    FeedPromotion,
    FeedPromotionPlaylist,
    FeedWizardArtists,
    FeedWizardEntryBlock,
    FeedWizardGenres,
    FileDownloadInfo,
    FileInfo,
    FileInfoBatch,
    ForeignAgent,
    GeneratedPlaylist,
    GenerativeStream,
    GenerativeStreamData,
    GenerativeStreamFeedback,
    GenerativeStreamInfo,
    Icon,
    Id,
    Images,
    InfiniteFeed,
    InfiniteFeedEntity,
    InfiniteFeedRow,
    InvocationInfo,
    Label,
    LandingItem,
    LandingItemData,
    LandingItems,
    LandingItemStyle,
    LandingItemsWeb,
    LandingItemsWebMeta,
    LibraryIds,
    LicenceTextPart,
    Like,
    LikedAlbumsPage,
    LikedArtistsPage,
    Link,
    Lyrics,
    LyricsInfo,
    LyricsMajor,
    LyricView,
    LyricViewsStatus,
    MadeFor,
    MadeForUser,
    MainPageAction,
    MainPageAnimation,
    MainPageCommunication,
    MainPageCover,
    MainPageImage,
    MainPageLabel,
    Major,
    Masterhub,
    MetaData,
    Metatag,
    MetatagAlbums,
    MetatagArtistEntry,
    MetatagArtists,
    MetatagLeaf,
    MetatagPlaylists,
    Metatags,
    MetatagSortByValue,
    MetatagTitle,
    MetatagTree,
    MixLink,
    MusicHistory,
    MusicHistoryContextFullModel,
    MusicHistoryGroup,
    MusicHistoryItem,
    MusicHistoryItemData,
    MusicHistoryItemId,
    MusicHistoryItems,
    MusicHistoryTab,
    NewEpisodes,
    NewEpisodesBlock,
    NewEpisodesEntity,
    NonAutoRenewable,
    NonMusicAbout,
    NonMusicAboutArtist,
    NonMusicEpisodeAbout,
    Normalization,
    OAuthToken,
    OpenGraphData,
    Operator,
    Pager,
    PassportPhone,
    Permissions,
    PersonalPlaylistsData,
    PersonalTopArtist,
    PersonalTopArtists,
    Pin,
    PinData,
    PinsList,
    Play,
    PlayContext,
    PlayContextsData,
    PlayCounter,
    PlayerInformer,
    PlayerInformerAnalytics,
    PlayerInformerConcert,
    PlayerInformerData,
    PlayerInformerDonation,
    PlayerInformerEntry,
    PlayerInformerImage,
    PlayerInformers,
    PlayerInformerTrack,
    Playlist,
    PlaylistAbsence,
    PlaylistAvailability,
    PlaylistId,
    PlaylistPersonalData,
    PlaylistSearchTracks,
    PlaylistSimilarEntities,
    PlaylistsList,
    PlaylistTrailer,
    Plus,
    PoetryLoverMatch,
    Presaves,
    Price,
    Product,
    PromoAlbum,
    PromoBanner,
    PromoBannerReporting,
    PromoBanners,
    PromoBannersReporting,
    PromoCard,
    PromoCardButton,
    PromoCards,
    PromoCardWave,
    PromoCodeActivation,
    PromoImpression,
    PromoPlaybackParams,
    Promotion,
    PromotionPreview,
    PromoUtm,
    Q2vSuggestion,
    Q2vSuggestionFeedback,
    Q2vSuggestions,
    RadioRegion,
    RadioRegions,
    RadioUserRegion,
    Ratings,
    RecapAnimation,
    RecapBackground,
    RecapBackwardEntry,
    RecapBlock,
    RecapButton,
    RecapButtonData,
    RecapCollageImage,
    RecapContent,
    RecapContentData,
    RecapDisclaimer,
    RecapFontSize,
    RecapImage,
    RecapLayout,
    RecapLogos,
    RecapMargin,
    RecapMeta,
    RecapRectangle,
    RecapSize,
    RecapSlide,
    RecapSlides,
    RecapState,
    RecapStatsItem,
    RecapText,
    RecapTextStyle,
    RecapUserAction,
    RecapUserActions,
    RecapVideo,
    RenewableRemainder,
    Restrictions,
    RotorCachedTrack,
    RotorCacheInterval,
    RotorCacheRecommendation,
    RotorOfflineRecommender,
    RotorSeed,
    RotorSession,
    RotorSessionInfo,
    RotorSessionTracks,
    RotorSettings,
    SearchBanner,
    SearchBestAlbum,
    SearchBestArtists,
    SearchBestOverview,
    SearchBestPlaylist,
    SearchBestReleases,
    SearchBestWave,
    SearchFeedback,
    SearchFilter,
    SearchMixed,
    SearchMixedItem,
    SearchResult,
    SearchWave,
    Sequence,
    SessionEvent,
    SessionFeedback,
    SessionFeedbacks,
    SessionPlayable,
    Settings,
    Shot,
    ShotData,
    ShotType,
    SimilarArtistData,
    SimilarArtistItem,
    SimilarArtistsBlock,
    SimilarEntityData,
    SimilarEntityItem,
    Skeleton,
    SkeletonArtistLink,
    SkeletonArtistPick,
    SkeletonArtistRelease,
    SkeletonBanner,
    SkeletonBlock,
    SkeletonBlockData,
    SkeletonCollection,
    SkeletonCollectionCard,
    SkeletonConcertMap,
    SkeletonConcertPlace,
    SkeletonConcerts,
    SkeletonContentTab,
    SkeletonContentTabs,
    SkeletonInStyle,
    SkeletonInStyleTab,
    SkeletonLikesAndHistory,
    SkeletonMetroStation,
    SkeletonNewReleases,
    SkeletonOpenPlaylist,
    SkeletonPlaylistSummary,
    SkeletonPromotion,
    SkeletonPromotions,
    SkeletonRelease,
    SkeletonShowCondition,
    SkeletonSource,
    SkeletonSpecial,
    SkeletonSpecialTheme,
    SkeletonTab,
    SkeletonUnknownBlock,
    SkeletonViewAllAction,
    SkeletonWave,
    SkeletonWaves,
    SkeletonWavesTab,
    SkeletonWavesTabs,
    SmartPreviewParams,
    SpecialHeader,
    SpecialHeaderButton,
    SpecialHeaderDoodle,
    SpecialHeaderTheme,
    SplashScreen,
    SplashScreenData,
    SplashScreenRule,
    Station,
    StationData,
    StationResult,
    Stats,
    Status,
    StreamsProgress,
    Subscription,
    Tag,
    Title,
    TopByGenre,
    Track,
    TrackAvailability,
    TrackFilter,
    TrackFilters,
    TrackFullInfo,
    TrackId,
    TrackLyrics,
    TrackParameters,
    TrackPosition,
    TracksAvailability,
    TrackShort,
    TrackShortOld,
    TrackSimilarEntities,
    TrackStream,
    TracksV2,
    TrackTrailer,
    TrackV2,
    TrackV2Error,
    TrackWithAds,
    TrackWordsCards,
    TrailerInfo,
    UgcUpload,
    UpcomingAlbum,
    User,
    Value,
    Video,
    VideoSupplement,
    Vinyl,
    Wave,
    WaveAgent,
    WaveAgentEntity,
    WaveAnimations,
    WaveBatch,
    WaveBatchError,
    WaveBatchItem,
    WaveButton,
    WaveColors,
    WaveDefaultStation,
    WaveId,
    WaveRoom,
    WaveRoomMember,
    WaveRoomReference,
    WaveSettings,
    WaveSettingsBlock,
    WaveShare,
    WaveShareLink,
    Wheel,
    WheelContext,
    WheelContextData,
    WheelFeedback,
    WheelFeedbackItem,
    WheelItem,
    WheelItemData,
    WheelResumeFrom,
    WizardArtist,
    WizardCoordinate,
    WizardGenre,
    WizardInitialArtists,
    WizardLikes,
    WizardProgress,
    WizardSelectedArtist,
    WizardSimilarArtists,
    WizardStatus,
    WordsActionPayload,
    WordsActionPayloadData,
    WordsAnalyticPayload,
    WordsBigCard,
    WordsBigCardContext,
    WordsCard,
    WordsCardAction,
    WordsCardEntry,
    WordsCardFeedback,
    WordsCardSource,
    WordsViewedBigCard,
)

from . import (
    TestAccount,
    TestAccountAbout,
    TestAd,
    TestAdParams,
    TestAfterTrackAdParams,
    TestAlbum,
    TestAlbumActionButton,
    TestAlbumChart,
    TestAlbumChartItem,
    TestAlbumRelatedContentBlock,
    TestAlbumTrailerStatus,
    TestAlert,
    TestAlertButton,
    TestArtist,
    TestArtistAbout,
    TestArtistClipItem,
    TestArtistConcerts,
    TestArtistDeprecation,
    TestArtistDonationData,
    TestArtistDonationGoal,
    TestArtistDonationInfo,
    TestArtistDonationItem,
    TestArtistEvent,
    TestArtistExtraAction,
    TestArtistFamiliarCollection,
    TestArtistFamiliarWave,
    TestArtistInfo,
    TestArtistLink,
    TestArtistPlayerInfo,
    TestArtistSkeleton,
    TestArtistTrailerStatus,
    TestArtistWithConcerts,
    TestAutoRenewable,
    TestBest,
    TestBlock,
    TestBlockEntity,
    TestBookshelf,
    TestBookshelfBlock,
    TestBookshelfEntity,
    TestBookshelfOverview,
    TestBrand,
    TestCaseForms,
    TestCatalogue,
    TestCatalogueBanner,
    TestCatalogueBlock,
    TestCatalogueBlockEntity,
    TestCatalogueCategory,
    TestCatalogueMenuItem,
    TestCatalogueMenuTab,
    TestCataloguePromotion,
    TestCatalogueStation,
    TestCatalogueWidget,
    TestCategoryAlbums,
    TestChart,
    TestChartInfo,
    TestChartInfoMenuItem,
    TestChartPosition,
    TestClip,
    TestCollectionSyncChecksum,
    TestCollectionSyncError,
    TestCollectionSyncInfo,
    TestCollectionSyncItem,
    TestCollectionSyncPlaylistId,
    TestCollectionSyncPlaylistRevision,
    TestCollectionWaveItem,
    TestCollectionWaves,
    TestCombinedSession,
    TestCombinedSessionItem,
    TestCombinedSessionLanding,
    TestCombinedSessionQueueItem,
    TestConcert,
    TestConcertCashback,
    TestConcertDescription,
    TestConcertDetails,
    TestConcertEventInfo,
    TestConcertFeedItem,
    TestConcertInfo,
    TestConcertLocation,
    TestConcertMinPrice,
    TestConcertSkeleton,
    TestConcertTabRange,
    TestContentRestrictions,
    TestContest,
    TestContext,
    TestContinueListenItem,
    TestContinueListenItemData,
    TestContinueListenShelf,
    TestCounts,
    TestCover,
    TestCoverDerivedColors,
    TestCredit,
    TestCustomWave,
    TestDay,
    TestDeactivation,
    TestDeprecation,
    TestDescription,
    TestDeviceCode,
    TestDisclaimerDetails,
    TestDisclaimerInfo,
    TestDiscreteScale,
    TestDivLayout,
    TestDynamicPageAction,
    TestDynamicPageAnchor,
    TestDynamicPageButton,
    TestDynamicPageContent,
    TestDynamicPageScreen,
    TestDynamicPageTrigger,
    TestDynamicPageTriggerMeta,
    TestEditorialAlbums,
    TestEditorialPlaylists,
    TestEnum,
    TestEvent,
    TestExperimentDetail,
    TestExperimentDetailValue,
    TestExternalStreamingLink,
    TestExternalStreamingLinks,
    TestExternalStreamingService,
    TestFade,
    TestFamilyInviteInfo,
    TestFeedPromotion,
    TestFeedWizardArtists,
    TestFeedWizardEntryBlock,
    TestFileDownloadInfo,
    TestForeignAgent,
    TestGeneratedPlaylist,
    TestGenerativeStream,
    TestGenerativeStreamData,
    TestGenerativeStreamFeedback,
    TestGenerativeStreamInfo,
    TestIcon,
    TestId,
    TestImages,
    TestInfiniteFeed,
    TestInfiniteFeedEntity,
    TestInfiniteFeedRow,
    TestInvocationInfo,
    TestLabel,
    TestLandingItem,
    TestLandingItemData,
    TestLandingItems,
    TestLandingItemStyle,
    TestLandingItemsWebMeta,
    TestLibraryIds,
    TestLicenceTextPart,
    TestLink,
    TestLyrics,
    TestLyricsInfo,
    TestLyricsMajor,
    TestLyricView,
    TestLyricViewsStatus,
    TestMadeForUser,
    TestMainPageAction,
    TestMainPageAnimation,
    TestMainPageImage,
    TestMainPageLabel,
    TestMajor,
    TestMetaData,
    TestMetatag,
    TestMetatagAlbums,
    TestMetatagArtists,
    TestMetatagLeaf,
    TestMetatagPlaylists,
    TestMetatagSortByValue,
    TestMetatagTitle,
    TestMetatagTree,
    TestMixLink,
    TestMusicHistoryContextFullModel,
    TestMusicHistoryItem,
    TestMusicHistoryItemId,
    TestMusicHistoryTab,
    TestNewEpisodes,
    TestNewEpisodesBlock,
    TestNewEpisodesEntity,
    TestNonAutoRenewable,
    TestNonMusicAbout,
    TestNonMusicAboutArtist,
    TestNonMusicEpisodeAbout,
    TestNormalization,
    TestOAuthToken,
    TestOpenGraphData,
    TestOperator,
    TestPager,
    TestPassportPhone,
    TestPermissions,
    TestPersonalPlaylistsData,
    TestPersonalTopArtist,
    TestPin,
    TestPinData,
    TestPlay,
    TestPlayContext,
    TestPlayCounter,
    TestPlayerInformer,
    TestPlayerInformerAnalytics,
    TestPlayerInformerData,
    TestPlayerInformerDonation,
    TestPlayerInformerEntry,
    TestPlayerInformerImage,
    TestPlayerInformerTrack,
    TestPlaylist,
    TestPlaylistAbsence,
    TestPlaylistAvailability,
    TestPlaylistId,
    TestPlaylistPersonalData,
    TestPlaylistSearchTracks,
    TestPlaylistTrailer,
    TestPlus,
    TestPoetryLoverMatch,
    TestPrice,
    TestProduct,
    TestPromoAlbum,
    TestPromoBanner,
    TestPromoBannerReporting,
    TestPromoCard,
    TestPromoCardButton,
    TestPromoCardWave,
    TestPromoCodeActivation,
    TestPromoImpression,
    TestPromoPlaybackParams,
    TestPromotion,
    TestPromoUtm,
    TestQ2vSuggestion,
    TestQ2vSuggestionFeedback,
    TestQ2vSuggestions,
    TestR128,
    TestRadioRegion,
    TestRatings,
    TestRecapAnimation,
    TestRecapBackground,
    TestRecapBackwardEntry,
    TestRecapBlock,
    TestRecapButton,
    TestRecapButtonData,
    TestRecapContent,
    TestRecapContentData,
    TestRecapDisclaimer,
    TestRecapFontSize,
    TestRecapImage,
    TestRecapLayout,
    TestRecapLogos,
    TestRecapMargin,
    TestRecapMeta,
    TestRecapRectangle,
    TestRecapSize,
    TestRecapSlide,
    TestRecapSlides,
    TestRecapState,
    TestRecapStatsItem,
    TestRecapText,
    TestRecapTextStyle,
    TestRecapUserAction,
    TestRecapVideo,
    TestRenewableRemainder,
    TestRotorCachedTrack,
    TestRotorCacheInterval,
    TestRotorCacheRecommendation,
    TestRotorOfflineRecommender,
    TestRotorSeed,
    TestRotorSession,
    TestRotorSessionInfo,
    TestRotorSessionTracks,
    TestRotorSettings,
    TestSearchBanner,
    TestSearchBestAlbum,
    TestSearchBestArtists,
    TestSearchBestOverview,
    TestSearchBestPlaylist,
    TestSearchBestReleases,
    TestSearchBestWave,
    TestSearchFeedback,
    TestSearchFilter,
    TestSearchMixed,
    TestSearchMixedItem,
    TestSearchResult,
    TestSearchWave,
    TestSequence,
    TestSessionEvent,
    TestSessionFeedback,
    TestSessionFeedbacks,
    TestSessionPlayable,
    TestSettings,
    TestShot,
    TestShotData,
    TestShotType,
    TestSimilarArtistItem,
    TestSimilarEntityItem,
    TestSkeleton,
    TestSkeletonArtistRelease,
    TestSkeletonBanner,
    TestSkeletonBlock,
    TestSkeletonBlockData,
    TestSkeletonCollectionCard,
    TestSkeletonConcertMap,
    TestSkeletonConcertPlace,
    TestSkeletonContentTab,
    TestSkeletonInStyleTab,
    TestSkeletonMetroStation,
    TestSkeletonPlaylistSummary,
    TestSkeletonPromotion,
    TestSkeletonRelease,
    TestSkeletonShowCondition,
    TestSkeletonSource,
    TestSkeletonSpecial,
    TestSkeletonSpecialTheme,
    TestSkeletonTab,
    TestSkeletonUnknownBlock,
    TestSkeletonViewAllAction,
    TestSkeletonWave,
    TestSkeletonWavesTab,
    TestSmartPreviewParams,
    TestSpecialHeader,
    TestSpecialHeaderButton,
    TestSpecialHeaderTheme,
    TestSplashScreen,
    TestSplashScreenRule,
    TestStation,
    TestStationData,
    TestStationResult,
    TestStats,
    TestStatus,
    TestStreamsProgress,
    TestSubscription,
    TestTag,
    TestTitle,
    TestTopByGenre,
    TestTrack,
    TestTrackAvailability,
    TestTrackFilter,
    TestTrackFullInfo,
    TestTrackId,
    TestTrackLyrics,
    TestTrackParameters,
    TestTrackPosition,
    TestTrackShort,
    TestTrackShortOld,
    TestTrackStream,
    TestTrackTrailer,
    TestTrackV2,
    TestTrackV2Error,
    TestTrackWithAds,
    TestTrackWordsCards,
    TestTrailerInfo,
    TestUgcUpload,
    TestUpcomingAlbum,
    TestUser,
    TestValue,
    TestVideo,
    TestVideoSupplement,
    TestVinyl,
    TestWave,
    TestWaveAgent,
    TestWaveAgentEntity,
    TestWaveAnimations,
    TestWaveBatchError,
    TestWaveButton,
    TestWaveColors,
    TestWaveDefaultStation,
    TestWaveId,
    TestWaveRoom,
    TestWaveRoomMember,
    TestWaveRoomReference,
    TestWaveSettingsBlock,
    TestWaveShareLink,
    TestWheel,
    TestWheelContext,
    TestWheelContextData,
    TestWheelFeedback,
    TestWheelFeedbackItem,
    TestWheelItem,
    TestWheelItemData,
    TestWheelResumeFrom,
    TestWizardArtist,
    TestWizardCoordinate,
    TestWizardGenre,
    TestWizardInitialArtists,
    TestWizardLikes,
    TestWizardProgress,
    TestWizardSelectedArtist,
    TestWizardSimilarArtists,
    TestWizardStatus,
    TestWordsActionPayload,
    TestWordsActionPayloadData,
    TestWordsAnalyticPayload,
    TestWordsBigCard,
    TestWordsBigCardContext,
    TestWordsCard,
    TestWordsCardAction,
    TestWordsCardEntry,
    TestWordsCardFeedback,
    TestWordsCardSource,
    TestWordsViewedBigCard,
)

ResultItem = Union[
    Track,
    Artist,
    Album,
    Playlist,
    Video,
    GeneratedPlaylist,
    Promotion,
    ChartItem,
    PlayContext,
    MixLink,
    PersonalPlaylistsData,
    PlayContextsData,
    User,
]
SearchItem = Union[Track, Artist, Album, Playlist, Video, User]
BlockEntityData = Union[GeneratedPlaylist, Promotion, Album, Playlist, ChartItem, PlayContext, MixLink]
BlockData = Union[PersonalPlaylistsData, PlayContextsData]


def as_search_item(item: ResultItem) -> SearchItem:
    assert isinstance(item, (Track, Artist, Album, Playlist, Video, User))
    return item


def as_block_entity_data(item: ResultItem) -> BlockEntityData:
    assert isinstance(item, (GeneratedPlaylist, Promotion, Album, Playlist, ChartItem, PlayContext, MixLink))
    return item


def as_block_data(item: ResultItem) -> BlockData:
    assert isinstance(item, (PersonalPlaylistsData, PlayContextsData))
    return item


class ArtistFactory:
    def __init__(
        self,
        cover: Cover,
        counts: Counts,
        ratings: Ratings,
        link: Link,
        description: Description,
        content_restrictions: ContentRestrictions,
        cover_derived_colors: CoverDerivedColors,
        album_action_button: AlbumActionButton,
        artist_donation_info: ArtistDonationInfo,
        artist_trailer_status: ArtistTrailerStatus,
        artist_deprecation: ArtistDeprecation,
        artist_extra_action: ArtistExtraAction,
    ) -> None:
        self.cover = cover
        self.counts = counts
        self.ratings = ratings
        self.link = link
        self.description = description
        self.content_restrictions = content_restrictions
        self.cover_derived_colors = cover_derived_colors
        self.album_action_button = album_action_button
        self.artist_donation_info = artist_donation_info
        self.artist_trailer_status = artist_trailer_status
        self.artist_deprecation = artist_deprecation
        self.artist_extra_action = artist_extra_action

    def get(self, popular_tracks: List[Track], decomposed: Optional[List[Union[str, Artist]]] = None) -> Artist:
        return Artist(
            TestArtist.id,
            TestArtist.error,
            TestArtist.reason,
            TestArtist.name,
            self.cover,
            TestArtist.various,
            TestArtist.composer,
            TestArtist.genres,
            TestArtist.og_image,
            TestArtist.op_image,
            TestArtist.no_pictures_from_search,
            self.counts,
            TestArtist.available,
            self.ratings,
            [self.link],
            TestArtist.tickets_available,
            TestArtist.likes_count,
            popular_tracks,
            TestArtist.regions,
            decomposed,
            TestArtist.full_names,
            TestArtist.hand_made_description,
            self.description,
            TestArtist.countries,
            TestArtist.en_wikipedia_link,
            TestArtist.db_aliases,
            TestArtist.aliases,
            TestArtist.init_date,
            TestArtist.end_date,
            TestArtist.ya_money_id,
            TestArtist.disclaimers,
            self.content_restrictions,
            derived_colors=self.cover_derived_colors,
            action_button=self.album_action_button,
            donation_info=self.artist_donation_info,
            has_trailer=TestArtist.has_trailer,
            trailer=self.artist_trailer_status,
            deprecation=self.artist_deprecation,
            extra_actions=[self.artist_extra_action],
        )


@pytest.fixture(scope='session')
def artist_factory(
    cover: Cover,
    counts: Counts,
    ratings: Ratings,
    link: Link,
    description: Description,
    content_restrictions: ContentRestrictions,
    cover_derived_colors: CoverDerivedColors,
    album_action_button: AlbumActionButton,
    artist_donation_info: ArtistDonationInfo,
    artist_trailer_status: ArtistTrailerStatus,
    artist_deprecation: ArtistDeprecation,
    artist_extra_action: ArtistExtraAction,
) -> ArtistFactory:
    return ArtistFactory(
        cover,
        counts,
        ratings,
        link,
        description,
        content_restrictions,
        cover_derived_colors,
        album_action_button,
        artist_donation_info,
        artist_trailer_status,
        artist_deprecation,
        artist_extra_action,
    )


@pytest.fixture(scope='session')
def artist(
    artist_factory: ArtistFactory, track_without_artists_and_albums: Track, artist_decomposed: List[Union[str, Artist]]
) -> Artist:
    return artist_factory.get([track_without_artists_and_albums], artist_decomposed)


@pytest.fixture(scope='session')
def artist_without_nested_artist(artist_factory: ArtistFactory, track_without_artists_and_albums: Track) -> Artist:
    return artist_factory.get([track_without_artists_and_albums])


@pytest.fixture(scope='session')
def artist_without_tracks(artist_factory: ArtistFactory) -> Artist:
    return artist_factory.get([])


@pytest.fixture(scope='session')
def artist_decomposed(artist_without_nested_artist: Artist) -> List[Union[str, Artist]]:
    return [' & ', artist_without_nested_artist]


class TrackFactory:
    def __init__(
        self,
        major: Major,
        normalization: Normalization,
        user: User,
        meta_data: MetaData,
        poetry_lover_match: PoetryLoverMatch,
        r_128: R128,
        lyrics_info: LyricsInfo,
        chart: Chart,
        cover: Cover,
    ) -> None:
        self.major = major
        self.normalization = normalization
        self.user = user
        self.meta_data = meta_data
        self.poetry_lover_match = poetry_lover_match
        self.r_128 = r_128
        self.lyrics_info = lyrics_info
        self.chart = chart
        self.cover = cover

    def get(
        self, artists: List[Artist], albums: List[Album], track_without_nested_tracks: Optional[Track] = None
    ) -> Track:
        return Track(
            TestTrack.id,
            TestTrack.title,
            TestTrack.available,
            artists,
            albums,
            TestTrack.available_for_premium_users,
            TestTrack.lyrics_available,
            [self.poetry_lover_match],
            TestTrack.best,
            TestTrack.real_id,
            TestTrack.og_image,
            TestTrack.type,
            TestTrack.cover_uri,
            self.major,
            TestTrack.duration_ms,
            TestTrack.storage_dir,
            TestTrack.file_size,
            track_without_nested_tracks,
            track_without_nested_tracks,
            self.normalization,
            TestTrack.error,
            TestTrack.can_publish,
            TestTrack.state,
            TestTrack.desired_visibility,
            TestTrack.filename,
            self.user,
            self.meta_data,
            TestTrack.regions,
            TestTrack.available_as_rbt,
            TestTrack.content_warning,
            TestTrack.explicit,
            TestTrack.preview_duration_ms,
            TestTrack.available_full_without_permission,
            TestTrack.version,
            TestTrack.remember_position,
            TestTrack.background_video_uri,
            TestTrack.short_description,
            TestTrack.is_suitable_for_children,
            TestTrack.track_source,
            TestTrack.available_for_options,
            self.r_128,
            self.lyrics_info,
            TestTrack.track_sharing_flag,
            chart=self.chart,
            clip_ids=TestTrack.clip_ids,
            isrc=TestTrack.isrc,
            ugc_artist_name=TestTrack.ugc_artist_name,
            podcast_episode_type=TestTrack.podcast_episode_type,
            pub_date=TestTrack.pub_date,
            cutout_cover=self.cover,
        )


@pytest.fixture(scope='session')
def track_factory(
    major: Major,
    normalization: Normalization,
    user: User,
    meta_data: MetaData,
    poetry_lover_match: PoetryLoverMatch,
    r_128: R128,
    lyrics_info: LyricsInfo,
    chart: Chart,
    cover: Cover,
) -> TrackFactory:
    return TrackFactory(major, normalization, user, meta_data, poetry_lover_match, r_128, lyrics_info, chart, cover)


@pytest.fixture(scope='session')
def track(track_factory: TrackFactory, artist: Artist, album: Album, track_without_nested_tracks: Track) -> Track:
    return track_factory.get([artist], [album], track_without_nested_tracks)


@pytest.fixture(scope='session')
def track_without_artists(track_factory: TrackFactory, album: Album) -> Track:
    return track_factory.get([], [album])


@pytest.fixture(scope='session')
def track_without_albums(track_factory: TrackFactory, artist: Artist) -> Track:
    return track_factory.get([artist], [])


@pytest.fixture(scope='session')
def track_without_artists_and_albums(track_factory: TrackFactory) -> Track:
    return track_factory.get([], [])


@pytest.fixture(scope='session')
def track_without_nested_tracks(artist: Artist, album: Album, track_factory: TrackFactory) -> Track:
    return track_factory.get([artist], [album])


@pytest.fixture(scope='session')
def lyrics_major() -> LyricsMajor:
    return LyricsMajor(
        TestLyricsMajor.id,
        TestLyricsMajor.name,
        TestLyricsMajor.pretty_name,
    )


@pytest.fixture(scope='session')
def track_lyrics(lyrics_major: LyricsMajor) -> TrackLyrics:
    return TrackLyrics(
        TestTrackLyrics.download_url,
        TestTrackLyrics.lyric_id,
        TestTrackLyrics.external_lyric_id,
        TestTrackLyrics.writer,
        lyrics_major,
    )


@pytest.fixture(scope='session')
def album_action_button() -> AlbumActionButton:
    return AlbumActionButton(
        TestAlbumActionButton.text,
        TestAlbumActionButton.url,
        TestAlbumActionButton.color,
        TestAlbumActionButton.view_browser,
        TestAlbumActionButton.web_url,
    )


class AlbumFactory:
    def __init__(
        self,
        label: Union[Label, str],
        track_position: TrackPosition,
        album_action_button: AlbumActionButton,
        cover: Cover,
        cover_derived_colors: CoverDerivedColors,
        custom_wave: CustomWave,
        album_trailer_status: AlbumTrailerStatus,
        pager: Pager,
    ) -> None:
        self.labels: Union[List[Label], List[str]]
        if isinstance(label, Label):
            self.labels = [label]
        else:
            self.labels = [label]
        self.track_position = track_position
        self.album_action_button = album_action_button
        self.cover = cover
        self.cover_derived_colors = cover_derived_colors
        self.custom_wave = custom_wave
        self.album_trailer_status = album_trailer_status
        self.pager = pager

    def get(
        self,
        artists: List[Artist],
        volumes: List[List[Track]],
        albums: Optional[List[Album]] = None,
        deprecation: Optional[Deprecation] = None,
    ) -> Album:
        return Album(
            TestAlbum.id,
            TestAlbum.error,
            TestAlbum.title,
            TestAlbum.track_count,
            artists,
            self.labels,
            TestAlbum.available,
            TestAlbum.available_for_premium_users,
            TestAlbum.version,
            TestAlbum.cover_uri,
            TestAlbum.content_warning,
            TestAlbum.original_release_year,
            TestAlbum.genre,
            TestAlbum.text_color,
            TestAlbum.short_description,
            TestAlbum.description,
            TestAlbum.is_premiere,
            TestAlbum.is_banner,
            TestAlbum.meta_type,
            TestAlbum.storage_dir,
            TestAlbum.og_image,
            TestAlbum.buy,
            TestAlbum.recent,
            TestAlbum.very_important,
            TestAlbum.available_for_mobile,
            TestAlbum.available_partially,
            TestAlbum.bests,
            albums if albums is not None else [],
            TestAlbum.prerolls,
            volumes,
            TestAlbum.year,
            TestAlbum.release_date,
            TestAlbum.type,
            self.track_position,
            TestAlbum.regions,
            TestAlbum.available_as_rbt,
            TestAlbum.lyrics_available,
            TestAlbum.remember_position,
            albums,
            TestAlbum.duration_ms,
            TestAlbum.explicit,
            TestAlbum.start_date,
            TestAlbum.likes_count,
            deprecation,
            TestAlbum.available_regions,
            TestAlbum.available_for_options,
            disclaimers=TestAlbum.disclaimers,
            action_button=self.album_action_button,
            cover=self.cover,
            derived_colors=self.cover_derived_colors,
            meta_tag_id=TestAlbum.meta_tag_id,
            child_content=TestAlbum.child_content,
            background_image_url=TestAlbum.background_image_url,
            custom_wave=self.custom_wave,
            duration_sec=TestAlbum.duration_sec,
            has_trailer=TestAlbum.has_trailer,
            trailer=self.album_trailer_status,
            pager=self.pager,
            sort_order=TestAlbum.sort_order,
            background_video_id=TestAlbum.background_video_id,
            background_video_url=TestAlbum.background_video_url,
        )


@pytest.fixture(scope='session')
def album_factory(
    label: Union[Label, str],
    track_position: TrackPosition,
    album_action_button: AlbumActionButton,
    cover: Cover,
    cover_derived_colors: CoverDerivedColors,
    custom_wave: CustomWave,
    album_trailer_status: AlbumTrailerStatus,
    pager: Pager,
) -> AlbumFactory:
    return AlbumFactory(
        label,
        track_position,
        album_action_button,
        cover,
        cover_derived_colors,
        custom_wave,
        album_trailer_status,
        pager,
    )


@pytest.fixture(scope='session')
def album(
    album_factory: AlbumFactory,
    artist_without_tracks: Artist,
    track_without_albums: Track,
    album_without_nested_albums: Album,
    deprecation: Deprecation,
) -> Album:
    return album_factory.get(
        [artist_without_tracks], [[track_without_albums]], [album_without_nested_albums], deprecation
    )


@pytest.fixture(scope='session')
def album_without_tracks(album_factory: AlbumFactory, artist_without_tracks: Artist) -> Album:
    return album_factory.get([artist_without_tracks], [])


@pytest.fixture(scope='session')
def album_without_nested_albums(
    album_factory: AlbumFactory, artist_without_tracks: Artist, track_without_albums: Track
) -> Album:
    return album_factory.get([artist_without_tracks], [[track_without_albums]])


class PlaylistFactory:
    def __init__(
        self,
        user: User,
        cover: Cover,
        made_for: MadeFor,
        track_short: TrackShort,
        play_counter: PlayCounter,
        playlist_absence: PlaylistAbsence,
        artist: Artist,
        track_id: TrackId,
        contest: Contest,
        open_graph_data: OpenGraphData,
        brand: Brand,
        custom_wave: CustomWave,
        pager: Pager,
        album_action_button: AlbumActionButton,
        cover_derived_colors: CoverDerivedColors,
        made_for_user: MadeForUser,
    ) -> None:
        self.user = user
        self.cover = cover
        self.made_for = made_for
        self.track_short = track_short
        self.play_counter = play_counter
        self.playlist_absence = playlist_absence
        self.artist = artist
        self.track_id = track_id
        self.contest = contest
        self.open_graph_data = open_graph_data
        self.brand = brand
        self.custom_wave = custom_wave
        self.pager = pager
        self.album_action_button = album_action_button
        self.cover_derived_colors = cover_derived_colors
        self.made_for_user = made_for_user

    def get(self, similar_playlists: List[Playlist], last_owner_playlists: List[Playlist]) -> Playlist:
        return Playlist(
            self.cover,
            self.user,
            self.made_for,
            self.play_counter,
            self.playlist_absence,
            TestPlaylist.uid,
            TestPlaylist.kind,
            TestPlaylist.title,
            TestPlaylist.track_count,
            TestPlaylist.tags,
            TestPlaylist.revision,
            TestPlaylist.snapshot,
            TestPlaylist.visibility,
            TestPlaylist.collective,
            TestPlaylist.url_part,
            TestPlaylist.created,
            TestPlaylist.modified,
            TestPlaylist.available,
            TestPlaylist.is_banner,
            TestPlaylist.is_premiere,
            TestPlaylist.duration_ms,
            TestPlaylist.og_image,
            TestPlaylist.og_title,
            TestPlaylist.og_description,
            TestPlaylist.image,
            self.cover,
            self.contest,
            TestPlaylist.background_color,
            TestPlaylist.text_color,
            TestPlaylist.id_for_from,
            TestPlaylist.dummy_description,
            TestPlaylist.dummy_page_description,
            self.cover,
            self.cover,
            self.open_graph_data,
            self.brand,
            TestPlaylist.metrika_id,
            TestPlaylist.coauthors,
            [self.artist],
            [self.track_id],
            [self.track_short],
            TestPlaylist.prerolls,
            TestPlaylist.likes_count,
            similar_playlists,
            last_owner_playlists,
            TestPlaylist.generated_playlist_type,
            TestPlaylist.animated_cover_uri,
            TestPlaylist.ever_played,
            TestPlaylist.description,
            TestPlaylist.description_formatted,
            TestPlaylist.playlist_uuid,
            TestPlaylist.type,
            TestPlaylist.ready,
            TestPlaylist.is_for_from,
            TestPlaylist.regions,
            self.custom_wave,
            self.pager,
            action_button=self.album_action_button,
            artist_playlist_type=TestPlaylist.artist_playlist_type,
            child_content=TestPlaylist.child_content,
            derived_colors=self.cover_derived_colors,
            made_for_user=self.made_for_user,
            personal_color=TestPlaylist.personal_color,
        )


@pytest.fixture(scope='session')
def playlist_factory(
    user: User,
    cover: Cover,
    made_for: MadeFor,
    track_short: TrackShort,
    play_counter: PlayCounter,
    playlist_absence: PlaylistAbsence,
    artist: Artist,
    track_id: TrackId,
    contest: Contest,
    open_graph_data: OpenGraphData,
    brand: Brand,
    custom_wave: CustomWave,
    pager: Pager,
    album_action_button: AlbumActionButton,
    cover_derived_colors: CoverDerivedColors,
    made_for_user: MadeForUser,
) -> PlaylistFactory:
    return PlaylistFactory(
        user,
        cover,
        made_for,
        track_short,
        play_counter,
        playlist_absence,
        artist,
        track_id,
        contest,
        open_graph_data,
        brand,
        custom_wave,
        pager,
        album_action_button,
        cover_derived_colors,
        made_for_user,
    )


@pytest.fixture(scope='session')
def playlist(playlist_factory: PlaylistFactory, playlist_without_nested_playlists: Playlist) -> Playlist:
    return playlist_factory.get([playlist_without_nested_playlists], [playlist_without_nested_playlists])


@pytest.fixture(scope='session')
def playlist_without_nested_playlists(playlist_factory: PlaylistFactory) -> Playlist:
    return playlist_factory.get([], [])


@pytest.fixture(scope='session')
def generated_playlist(playlist: Playlist) -> GeneratedPlaylist:
    return GeneratedPlaylist(
        TestGeneratedPlaylist.type,
        TestGeneratedPlaylist.ready,
        TestGeneratedPlaylist.notify,
        playlist,
        TestGeneratedPlaylist.description,
        TestGeneratedPlaylist.preview_description,
    )


@pytest.fixture(scope='session')
def client() -> Client:
    return Client()


@pytest.fixture(scope='session')
def device_code() -> DeviceCode:
    return DeviceCode(
        TestDeviceCode.device_code,
        TestDeviceCode.user_code,
        TestDeviceCode.verification_url,
        TestDeviceCode.expires_in,
        TestDeviceCode.interval,
    )


@pytest.fixture(scope='session')
def oauth_token() -> OAuthToken:
    return OAuthToken(
        TestOAuthToken.access_token,
        TestOAuthToken.refresh_token,
        TestOAuthToken.expires_in,
        TestOAuthToken.token_type,
    )


@pytest.fixture(scope='session')
def tag() -> Tag:
    return Tag(TestTag.id_, TestTag.value, TestTag.name, TestTag.og_description, TestTag.og_image)


@pytest.fixture(scope='session')
def brand() -> Brand:
    return Brand(
        TestBrand.image,
        TestBrand.background,
        TestBrand.reference,
        TestBrand.pixels,
        TestBrand.theme,
        TestBrand.playlist_theme,
        TestBrand.button,
    )


@pytest.fixture(scope='session')
def track_with_ads(track: Track) -> TrackWithAds:
    return TrackWithAds(TestTrackWithAds.type, track)


@pytest.fixture(scope='session')
def day(event: Event, track_with_ads: TrackWithAds, track: Track) -> Day:
    return Day(TestDay.day, [event], [track_with_ads], [track])


@pytest.fixture(scope='session')
def track_short() -> TrackShort:
    return TrackShort(TestTrackShort.id, TestTrackShort.timestamp, TestTrackShort.album_id)


@pytest.fixture(scope='session')
def track_short_old(track_id: TrackId) -> TrackShortOld:
    return TrackShortOld(track_id, TestTrackShortOld.timestamp)


@pytest.fixture(scope='session')
def video() -> Video:
    return Video(
        TestVideo.title,
        TestVideo.cover,
        TestVideo.embed_url,
        TestVideo.provider,
        TestVideo.provider_video_id,
        TestVideo.youtube_url,
        TestVideo.thumbnail_url,
        TestVideo.duration,
        TestVideo.text,
        TestVideo.html_auto_play_video_player,
        TestVideo.regions,
    )


@pytest.fixture(scope='session')
def vinyl() -> Vinyl:
    return Vinyl(
        TestVinyl.url,
        TestVinyl.title,
        TestVinyl.year,
        TestVinyl.price,
        TestVinyl.media,
        TestVinyl.offer_id,
        TestVinyl.artist_ids,
        TestVinyl.picture,
    )


@pytest.fixture(scope='session')
def play_context(track_short_old: TrackShortOld) -> PlayContext:
    return PlayContext(
        TestPlayContext.client_, TestPlayContext.context, TestPlayContext.context_item, [track_short_old]
    )


@pytest.fixture(scope='session')
def play_contexts_data(track_short_old: TrackShortOld) -> PlayContextsData:
    return PlayContextsData([track_short_old])


@pytest.fixture(scope='session')
def enum(value: Value) -> Enum:
    return Enum(TestEnum.type, TestEnum.name, [value])


@pytest.fixture(scope='session')
def icon() -> Icon:
    return Icon(TestIcon.background_color, TestIcon.image_url)


@pytest.fixture(scope='session')
def content_restrictions() -> ContentRestrictions:
    return ContentRestrictions(
        TestContentRestrictions.available,
        TestContentRestrictions.disclaimers,
    )


@pytest.fixture(scope='session')
def cover_derived_colors() -> CoverDerivedColors:
    return CoverDerivedColors(
        TestCoverDerivedColors.average,
        TestCoverDerivedColors.wave_text,
        TestCoverDerivedColors.mini_player,
        TestCoverDerivedColors.accent,
    )


@pytest.fixture(scope='session')
def cover(cover_derived_colors: CoverDerivedColors) -> Cover:
    return Cover(
        TestCover.type,
        TestCover.uri,
        TestCover.items_uri,
        TestCover.dir,
        TestCover.version,
        TestCover.custom,
        TestCover.is_custom,
        TestCover.copyright_name,
        TestCover.copyright_cline,
        TestCover.prefix,
        TestCover.error,
        TestCover.color,
        cover_derived_colors,
    )


@pytest.fixture(scope='session')
def concert_min_price() -> ConcertMinPrice:
    return ConcertMinPrice(
        TestConcertMinPrice.value,
        TestConcertMinPrice.currency,
        TestConcertMinPrice.currency_symbol,
    )


@pytest.fixture(scope='session')
def concert_cashback() -> ConcertCashback:
    return ConcertCashback(
        TestConcertCashback.title,
        TestConcertCashback.value_percent,
    )


@pytest.fixture(scope='session')
def concert_event_info() -> ConcertEventInfo:
    return ConcertEventInfo(
        TestConcertEventInfo.type,
    )


@pytest.fixture(scope='session')
def concert(
    concert_min_price: ConcertMinPrice,
    concert_cashback: ConcertCashback,
    concert_event_info: ConcertEventInfo,
    cover: Cover,
) -> Concert:
    return Concert(
        TestConcert.id,
        TestConcert.images,
        TestConcert.image_url,
        TestConcert.concert_title,
        TestConcert.afisha_url,
        TestConcert.city,
        TestConcert.place,
        TestConcert.address,
        TestConcert.datetime,
        TestConcert.content_rating,
        concert_min_price,
        concert_cashback,
        concert_event_info,
        cover,
        TestConcert.data_session_id,
    )


@pytest.fixture(scope='session')
def artist_concerts(concert: Concert) -> ArtistConcerts:
    return ArtistConcerts(
        TestArtistConcerts.artist_title,
        [concert],
    )


@pytest.fixture(scope='session')
def concert_description() -> ConcertDescription:
    return ConcertDescription(
        TestConcertDescription.text,
        TestConcertDescription.source,
    )


@pytest.fixture(scope='session')
def concert_location() -> ConcertLocation:
    return ConcertLocation(
        TestConcertLocation.id,
        TestConcertLocation.name,
    )


@pytest.fixture(scope='session')
def concert_locations(concert_location: ConcertLocation) -> ConcertLocations:
    return ConcertLocations(
        [concert_location],
    )


@pytest.fixture(scope='session')
def concert_tab_range() -> ConcertTabRange:
    return ConcertTabRange(
        TestConcertTabRange.offset,
        TestConcertTabRange.limit,
    )


@pytest.fixture(scope='session')
def concert_tab_config_data(concert_tab_range: ConcertTabRange) -> ConcertTabConfigData:
    return ConcertTabConfigData(
        concert_tab_range,
        concert_tab_range,
    )


@pytest.fixture(scope='session')
def concert_tab_config(concert_tab_config_data: ConcertTabConfigData) -> ConcertTabConfig:
    return ConcertTabConfig(
        concert_tab_config_data,
    )


@pytest.fixture(scope='session')
def concert_feed_item_data(concert: Concert, concert_min_price: ConcertMinPrice) -> ConcertFeedItemData:
    return ConcertFeedItemData(
        concert,
        concert_min_price,
    )


@pytest.fixture(scope='session')
def concert_feed_item(concert_feed_item_data: ConcertFeedItemData) -> ConcertFeedItem:
    return ConcertFeedItem(
        TestConcertFeedItem.type,
        concert_feed_item_data,
    )


@pytest.fixture(scope='session')
def concert_feed(concert_feed_item: ConcertFeedItem) -> ConcertFeed:
    return ConcertFeed(
        [concert_feed_item],
    )


@pytest.fixture(scope='session')
def concert_info(
    concert: Concert, concert_min_price: ConcertMinPrice, cover: Cover, concert_description: ConcertDescription
) -> ConcertInfo:
    return ConcertInfo(
        concert,
        concert_min_price,
        [cover],
        concert_description,
        TestConcertInfo.lead_artist_id,
    )


@pytest.fixture(scope='session')
def concert_skeleton(skeleton_block: SkeletonBlock) -> ConcertSkeleton:
    return ConcertSkeleton(
        TestConcertSkeleton.id,
        TestConcertSkeleton.title,
        [skeleton_block],
    )


@pytest.fixture(scope='session')
def open_graph_data(cover: Cover) -> OpenGraphData:
    return OpenGraphData(TestOpenGraphData.title, TestOpenGraphData.description, cover)


@pytest.fixture(scope='session')
def meta_data() -> MetaData:
    return MetaData(
        TestMetaData.album,
        TestMetaData.volume,
        TestMetaData.year,
        TestMetaData.number,
        TestMetaData.genre,
        TestMetaData.lyricist,
        TestMetaData.version,
        TestMetaData.composer,
    )


@pytest.fixture(scope='session')
def licence_text_part() -> LicenceTextPart:
    return LicenceTextPart(TestLicenceTextPart.text, TestLicenceTextPart.url)


@pytest.fixture(scope='session')
def link() -> Link:
    return Link(TestLink.title, TestLink.href, TestLink.type, TestLink.social_network)


@pytest.fixture(scope='session')
def invocation_info() -> InvocationInfo:
    return InvocationInfo(
        TestInvocationInfo.hostname,
        TestInvocationInfo.req_id,
        TestInvocationInfo.exec_duration_millis,
        TestInvocationInfo.app_name,
    )


@pytest.fixture(scope='session')
def settings(product: Product, price: Price) -> Settings:
    return Settings([product], [product], TestSettings.web_payment_url, TestSettings.promo_codes_enabled, price)


@pytest.fixture(scope='session')
def counts() -> Counts:
    return Counts(TestCounts.tracks, TestCounts.direct_albums, TestCounts.also_albums, TestCounts.also_tracks)


@pytest.fixture(scope='session')
def description() -> Description:
    return Description(TestDescription.text, TestDescription.uri)


@pytest.fixture(scope='session')
def deprecation() -> Deprecation:
    return Deprecation(TestDeprecation.target_album_id, TestDeprecation.status, TestDeprecation.done)


@pytest.fixture(scope='session')
def pager() -> Pager:
    return Pager(TestPager.total, TestPager.page, TestPager.per_page)


@pytest.fixture(scope='session')
def clip(artist: Artist, cover: Cover, content_restrictions: ContentRestrictions) -> Clip:
    return Clip(
        clip_id=TestClip.clip_id,
        title=TestClip.title,
        version=TestClip.version,
        player_id=TestClip.player_id,
        uuid=TestClip.uuid,
        thumbnail=TestClip.thumbnail,
        preview_url=TestClip.preview_url,
        duration=TestClip.duration,
        track_ids=TestClip.track_ids,
        artists=[artist],
        disclaimers=TestClip.disclaimers,
        explicit=TestClip.explicit,
        cover=cover,
        content_restrictions=content_restrictions,
    )


@pytest.fixture(scope='session')
def clips_will_like(clip: Clip, pager: Pager) -> ClipsWillLike:
    return ClipsWillLike(
        clips=[clip],
        pager=pager,
    )


@pytest.fixture(scope='session')
def artist_event(artist: Artist, track: Track) -> ArtistEvent:
    return ArtistEvent(artist, [track], [artist], TestArtistEvent.subscribed)


@pytest.fixture(scope='session')
def album_event(album: Album, track: Track) -> AlbumEvent:
    return AlbumEvent(album, [track])


@pytest.fixture(scope='session')
def video_supplement() -> VideoSupplement:
    return VideoSupplement(
        TestVideoSupplement.cover,
        TestVideoSupplement.provider,
        TestVideoSupplement.title,
        TestVideoSupplement.provider_video_id,
        TestVideoSupplement.url,
        TestVideoSupplement.embed_url,
        TestVideoSupplement.embed,
    )


@pytest.fixture(scope='session')
def ratings() -> Ratings:
    return Ratings(TestRatings.month, TestRatings.week, TestRatings.day)


@pytest.fixture(scope='session')
def made_for(user: User, case_forms: CaseForms) -> MadeFor:
    return MadeFor(user_info=user, case_forms=case_forms)


@pytest.fixture(scope='session')
def play_counter() -> PlayCounter:
    return PlayCounter(TestPlayCounter.value, TestPlayCounter.description, TestPlayCounter.updated)


@pytest.fixture(scope='session')
def playlist_absence() -> PlaylistAbsence:
    return PlaylistAbsence(TestPlaylistAbsence.kind, TestPlaylistAbsence.reason)


@pytest.fixture(scope='session')
def context() -> Context:
    return Context(TestContext.type_, TestContext.id_, TestContext.description)


@pytest.fixture(scope='session')
def case_forms() -> CaseForms:
    return CaseForms(
        TestCaseForms.nominative,
        TestCaseForms.genitive,
        TestCaseForms.dative,
        TestCaseForms.accusative,
        TestCaseForms.instrumental,
        TestCaseForms.prepositional,
    )


@pytest.fixture(scope='session')
def lyrics() -> Lyrics:
    return Lyrics(
        TestLyrics.id,
        TestLyrics.lyrics,
        TestLyrics.full_lyrics,
        TestLyrics.has_rights,
        TestLyrics.show_translation,
        TestLyrics.text_language,
        TestLyrics.url,
    )


@pytest.fixture(scope='session')
def poetry_lover_match() -> PoetryLoverMatch:
    return PoetryLoverMatch(TestPoetryLoverMatch.begin, TestPoetryLoverMatch.end, TestPoetryLoverMatch.line)


@pytest.fixture(scope='session')
def images() -> Images:
    return Images(TestImages._208x208, TestImages._300x300)


@pytest.fixture(scope='session')
def normalization() -> Normalization:
    return Normalization(TestNormalization.gain, TestNormalization.peak)


@pytest.fixture(scope='session')
def mix_link() -> MixLink:
    return MixLink(
        TestMixLink.title,
        TestMixLink.url,
        TestMixLink.url_scheme,
        TestMixLink.text_color,
        TestMixLink.background_color,
        TestMixLink.background_image_uri,
        TestMixLink.cover_white,
        TestMixLink.cover_uri,
    )


@pytest.fixture(scope='session')
def title() -> Title:
    return Title(TestTitle.title, TestTitle.full_title)


@pytest.fixture(scope='session')
def personal_playlists_data() -> PersonalPlaylistsData:
    return PersonalPlaylistsData(TestPersonalPlaylistsData.is_wizard_passed)


@pytest.fixture(scope='session')
def promotion() -> Promotion:
    return Promotion(
        TestPromotion.promo_id,
        TestPromotion.title,
        TestPromotion.subtitle,
        TestPromotion.heading,
        TestPromotion.url,
        TestPromotion.url_scheme,
        TestPromotion.text_color,
        TestPromotion.gradient,
        TestPromotion.image,
    )


@pytest.fixture(scope='session')
def discrete_scale(value: Value) -> DiscreteScale:
    return DiscreteScale(TestDiscreteScale.type, TestDiscreteScale.name, value, value)


@pytest.fixture(scope='session')
def major() -> Major:
    return Major(TestMajor.id, TestMajor.name)


@pytest.fixture(scope='session')
def permissions() -> Permissions:
    return Permissions(TestPermissions.until, TestPermissions.values, TestPermissions.default)


@pytest.fixture(scope='session')
def auto_renewable(product: Product, user: User) -> AutoRenewable:
    return AutoRenewable(
        TestAutoRenewable.expires,
        TestAutoRenewable.vendor,
        TestAutoRenewable.vendor_help_url,
        product,
        TestAutoRenewable.finished,
        user,
        TestAutoRenewable.product_id,
        TestAutoRenewable.order_id,
    )


@pytest.fixture(scope='session')
def passport_phone() -> PassportPhone:
    return PassportPhone(TestPassportPhone.phone)


@pytest.fixture(scope='session')
def renewable_remainder() -> RenewableRemainder:
    return RenewableRemainder(TestRenewableRemainder.days)


@pytest.fixture(scope='session')
def user() -> User:
    return User(
        TestUser.uid,
        TestUser.login,
        TestUser.name,
        TestUser.display_name,
        TestUser.full_name,
        TestUser.sex,
        TestUser.verified,
        TestUser.regions,
    )


@pytest.fixture(scope='session')
def account(passport_phone: PassportPhone) -> Account:
    return Account(
        TestAccount.now,
        TestAccount.service_available,
        TestAccount.region,
        TestAccount.uid,
        TestAccount.login,
        TestAccount.full_name,
        TestAccount.second_name,
        TestAccount.first_name,
        TestAccount.display_name,
        TestAccount.hosted_user,
        TestAccount.birthday,
        [passport_phone],
        TestAccount.registered_at,
        TestAccount.has_info_for_app_metrica,
        TestAccount.child,
        TestAccount.region_code,
        TestAccount.non_owner_family_member,
    )


@pytest.fixture(scope='session')
def plus() -> Plus:
    return Plus(TestPlus.has_plus, TestPlus.is_tutorial_completed, TestPlus.migrated)


@pytest.fixture(scope='session')
def price() -> Price:
    return Price(TestPrice.amount, TestPrice.currency)


@pytest.fixture(scope='session')
def subscription(
    renewable_remainder: RenewableRemainder,
    auto_renewable: AutoRenewable,
    operator: Operator,
    non_auto_renewable: NonAutoRenewable,
) -> Subscription:
    return Subscription(
        auto_renewable=[auto_renewable],
        family_auto_renewable=[auto_renewable],
        non_auto_renewable_remainder=renewable_remainder,
        had_any_subscription=TestSubscription.had_any_subscription,
        operator=[operator],
        non_auto_renewable=non_auto_renewable,
        can_start_trial=TestSubscription.can_start_trial,
        mcdonalds=TestSubscription.mcdonalds,
        end=TestSubscription.end,
    )


@pytest.fixture(scope='session')
def non_auto_renewable() -> NonAutoRenewable:
    return NonAutoRenewable(TestNonAutoRenewable.start, TestNonAutoRenewable.end)


@pytest.fixture(scope='session')
def deactivation() -> Deactivation:
    return Deactivation(TestDeactivation.method, TestDeactivation.instructions)


@pytest.fixture(scope='session')
def operator(deactivation: Deactivation) -> Operator:
    return Operator(
        TestOperator.product_id,
        TestOperator.phone,
        TestOperator.payment_regularity,
        [deactivation],
        TestOperator.title,
        TestOperator.suspended,
    )


@pytest.fixture(scope='session')
def rotor_settings() -> RotorSettings:
    return RotorSettings(
        TestRotorSettings.language,
        TestRotorSettings.diversity,
        TestRotorSettings.mood,
        TestRotorSettings.energy,
        TestRotorSettings.mood_energy,
    )


@pytest.fixture(scope='session')
def product(price: Price, licence_text_part: LicenceTextPart) -> Product:
    return Product(
        TestProduct.product_id,
        TestProduct.type,
        TestProduct.duration,
        TestProduct.trial_duration,
        TestProduct.feature,
        TestProduct.debug,
        TestProduct.plus,
        price,
        TestProduct.common_period_duration,
        TestProduct.cheapest,
        TestProduct.title,
        TestProduct.family_sub,
        TestProduct.fb_image,
        TestProduct.fb_name,
        TestProduct.family,
        TestProduct.features,
        TestProduct.description,
        TestProduct.available,
        TestProduct.trial_available,
        TestProduct.trial_period_duration,
        TestProduct.intro_period_duration,
        price,
        TestProduct.start_period_duration,
        price,
        [licence_text_part],
        TestProduct.vendor_trial_available,
        TestProduct.button_text,
        TestProduct.button_additional_text,
        TestProduct.payment_method_types,
    )


@pytest.fixture(scope='session')
def playlist_id() -> PlaylistId:
    return PlaylistId(TestPlaylistId.uid, TestPlaylistId.kind)


@pytest.fixture(scope='session')
def contest() -> Contest:
    return Contest(
        TestContest.contest_id, TestContest.status, TestContest.can_edit, TestContest.sent, TestContest.withdrawn
    )


@pytest.fixture(scope='session', params=[True, False])
def label(request: pytest.FixtureRequest, link: Link) -> Union[Label, str]:
    if request.param:
        return Label(
            TestLabel.id,
            TestLabel.name,
            TestLabel.description,
            TestLabel.description_formatted,
            TestLabel.image,
            [link],
            TestLabel.type,
        )

    return TestLabel.another_representation_of_label


@pytest.fixture(scope='session')
def track_position() -> TrackPosition:
    return TrackPosition(TestTrackPosition.volume, TestTrackPosition.index)


@pytest.fixture(scope='session')
def status(
    account: Account,
    permissions: Permissions,
    subscription: Subscription,
    plus: Plus,
    station_data: StationData,
    alert: Alert,
) -> Status:
    return Status(
        account,
        permissions,
        TestStatus.advertisement,
        subscription,
        TestStatus.cache_limit,
        TestStatus.subeditor,
        TestStatus.subeditor_level,
        plus,
        TestStatus.default_email,
        TestStatus.skips_per_hour,
        TestStatus.station_exists,
        station_data,
        alert,
        TestStatus.premium_region,
        TestStatus.experiment,
        TestStatus.pretrial_active,
        TestStatus.userhash,
        TestStatus.has_options,
    )


@pytest.fixture(scope='session')
def masterhub() -> Masterhub:
    return Masterhub(active_subscriptions=[], available_subscriptions=[])


@pytest.fixture(scope='session')
def station_data() -> StationData:
    return StationData(TestStationData.name)


@pytest.fixture(scope='session')
def alert_button() -> AlertButton:
    return AlertButton(TestAlertButton.text, TestAlertButton.bg_color, TestAlertButton.text_color, TestAlertButton.uri)


@pytest.fixture(scope='session')
def alert(alert_button: AlertButton) -> Alert:
    return Alert(
        TestAlert.alert_id,
        TestAlert.text,
        TestAlert.bg_color,
        TestAlert.text_color,
        TestAlert.alert_type,
        alert_button,
        TestAlert.close_button,
    )


@pytest.fixture(scope='session')
def chart(track_id: TrackId) -> Chart:
    return Chart(
        TestChart.position, TestChart.progress, TestChart.listeners, TestChart.shift, TestChart.bg_color, track_id
    )


@pytest.fixture(scope='session')
def event(track: Track, artist_event: ArtistEvent, album_event: AlbumEvent) -> Event:
    return Event(
        TestEvent.id,
        TestEvent.type,
        TestEvent.type_for_from,
        TestEvent.title,
        [track],
        [artist_event],
        [album_event],
        TestEvent.message,
        TestEvent.device,
        TestEvent.tracks_count,
        TestEvent.genre,
    )


@pytest.fixture(scope='session')
def chart_info_menu_item() -> ChartInfoMenuItem:
    return ChartInfoMenuItem(TestChartInfoMenuItem.title, TestChartInfoMenuItem.url, TestChartInfoMenuItem.selected)


@pytest.fixture(scope='session')
def chart_info_menu(chart_info_menu_item: ChartInfoMenuItem) -> ChartInfoMenu:
    return ChartInfoMenu([chart_info_menu_item])


@pytest.fixture(scope='session')
def chart_info(playlist: Playlist, chart_info_menu: ChartInfoMenu) -> ChartInfo:
    return ChartInfo(
        TestChartInfo.id,
        TestChartInfo.type,
        TestChartInfo.type_for_from,
        TestChartInfo.title,
        chart_info_menu,
        playlist,
        TestChartInfo.chart_description,
    )


@pytest.fixture(scope='session')
def track_id() -> TrackId:
    return TrackId(TestTrackId.id, TestTrackId.track_id, TestTrackId.album_id, TestTrackId.from_)


@pytest.fixture(scope='session')
def value() -> Value:
    return Value(TestValue.value, TestValue.name, TestValue.image_url, TestValue.serialized_seed, TestValue.unspecified)


@pytest.fixture(scope='session')
def id_() -> Id:
    return Id(TestId.type, TestId.tag)


@pytest.fixture(scope='session')
def sequence(track: Track, track_parameters: TrackParameters) -> Sequence:
    return Sequence(TestSequence.type, track, TestSequence.liked, track_parameters)


@pytest.fixture(scope='session')
def station(id_: Id, icon: Icon, restrictions: Restrictions) -> Station:
    return Station(
        id_,
        TestStation.name,
        icon,
        icon,
        TestStation.id_for_from,
        restrictions,
        restrictions,
        icon,
        TestStation.full_image_url,
        TestStation.mts_full_image_url,
        id_,
        TestStation.special_context,
        TestStation.listeners,
        TestStation.login,
        TestStation.full_name,
        TestStation.display_name,
        TestStation.visibility,
    )


@pytest.fixture(scope='session')
def shot_type() -> ShotType:
    return ShotType(TestShotType.id, TestShotType.title)


@pytest.fixture(scope='session')
def shot_data(shot_type: ShotType) -> ShotData:
    return ShotData(TestShotData.cover_uri, TestShotData.mds_url, TestShotData.shot_text, shot_type)


@pytest.fixture(scope='session')
def shot(shot_data: ShotData) -> Shot:
    return Shot(TestShot.order, TestShot.played, shot_data, TestShot.shot_id, TestShot.status)


@pytest.fixture(scope='session')
def chart_item(track: Track, chart: Chart) -> ChartItem:
    return ChartItem(track, chart)


@pytest.fixture(scope='session')
def station_result(station: Station, rotor_settings: RotorSettings, ad_params: AdParams) -> StationResult:
    return StationResult(
        station,
        rotor_settings,
        rotor_settings,
        ad_params,
        TestStationResult.explanation,
        TestStationResult.prerolls,
        TestStationResult.rup_title,
        TestStationResult.rup_description,
        TestStationResult.custom_name,
    )


@pytest.fixture(scope='session')
def after_track_ad_params() -> AfterTrackAdParams:
    return AfterTrackAdParams(
        partner_id=TestAfterTrackAdParams.partner_id,
        video_partner_id=TestAfterTrackAdParams.video_partner_id,
        category_id=TestAfterTrackAdParams.category_id,
        page_ref=TestAfterTrackAdParams.page_ref,
        target_ref=TestAfterTrackAdParams.target_ref,
        other_params=TestAfterTrackAdParams.other_params,
        ad_volume=TestAfterTrackAdParams.ad_volume,
    )


@pytest.fixture(scope='session')
def ad(after_track_ad_params: AfterTrackAdParams) -> Ad:
    return Ad(
        after_play=TestAd.after_play,
        after_skip=TestAd.after_skip,
        ads_params=after_track_ad_params,
    )


@pytest.fixture(scope='session')
def after_track_ad(ad: Ad) -> AfterTrackAd:
    return AfterTrackAd(ad=ad)


@pytest.fixture(scope='session')
def ad_params() -> AdParams:
    return AdParams(
        TestAdParams.partner_id,
        TestAdParams.category_id,
        TestAdParams.page_ref,
        TestAdParams.target_ref,
        TestAdParams.other_params,
        TestAdParams.ad_volume,
        TestAdParams.genre_id,
        TestAdParams.genre_name,
    )


@pytest.fixture(scope='session')
def restrictions(enum: Enum, discrete_scale: DiscreteScale) -> Restrictions:
    return Restrictions(enum, enum, discrete_scale, discrete_scale, enum)


@pytest.fixture(scope='session')
def results(
    track: Track,
    artist: Artist,
    album: Album,
    playlist: Playlist,
    video: Video,
    generated_playlist: GeneratedPlaylist,
    promotion: Promotion,
    chart_item: ChartItem,
    play_context: PlayContext,
    mix_link: MixLink,
    personal_playlists_data: PersonalPlaylistsData,
    play_contexts_data: PlayContextsData,
    user: User,
) -> Dict[int, ResultItem]:
    return {
        1: track,
        2: artist,
        3: album,
        4: playlist,
        5: video,
        6: generated_playlist,
        7: promotion,
        8: chart_item,
        9: play_context,
        10: mix_link,
        11: personal_playlists_data,
        12: play_contexts_data,
        13: user,
        14: album,
        15: track,
    }


@pytest.fixture(scope='session')
def types() -> Dict[int, str]:
    return {
        1: 'track',
        2: 'artist',
        3: 'album',
        4: 'playlist',
        5: 'video',
        6: 'personal-playlist',
        7: 'promotion',
        8: 'chart-item',
        9: 'play-context',
        10: 'mix-link',
        11: 'personal-playlists',
        12: 'play-contexts',
        13: 'user',
        14: 'podcast',
        15: 'podcast_episode',
    }


@pytest.fixture(scope='session', params=[1, 2, 3, 4, 5, 13, 14, 15])
def result_with_type(
    request: pytest.FixtureRequest,
    results: Dict[int, ResultItem],
    types: Dict[int, str],
) -> Tuple[SearchItem, str]:
    return as_search_item(results[request.param]), types[request.param]


@pytest.fixture(scope='session', params=[1, 2, 3, 4, 5, 13, 14, 15])
def best(
    request: pytest.FixtureRequest,
    results: Dict[int, ResultItem],
    types: Dict[int, str],
) -> Best:
    return Best(types[request.param], as_search_item(results[request.param]), TestBest.text)


@pytest.fixture(scope='session', params=[1, 2, 3, 4, 5, 13, 14, 15])
def best_with_result(
    request: pytest.FixtureRequest,
    results: Dict[int, ResultItem],
    types: Dict[int, str],
) -> Tuple[Best, SearchItem]:
    result = as_search_item(results[request.param])
    return Best(types[request.param], result, TestBest.text), result


@pytest.fixture(scope='session', params=[3, 4, 6, 7, 8, 9, 10])
def block_entity(
    request: pytest.FixtureRequest,
    results: Dict[int, ResultItem],
    types: Dict[int, str],
) -> BlockEntity:
    return BlockEntity(TestBlockEntity.id, types[request.param], as_block_entity_data(results[request.param]))


@pytest.fixture(scope='session')
def block(block_entity: BlockEntity, data_with_type: Tuple[BlockData, str]) -> Block:
    data, type_ = data_with_type

    return Block(
        TestBlock.id, type_, TestBlock.type_for_from, TestBlock.title, [block_entity], TestBlock.description, data
    )


@pytest.fixture(scope='session', params=[11, 12])
def data(
    request: pytest.FixtureRequest,
    results: Dict[int, ResultItem],
) -> BlockData:
    return as_block_data(results[request.param])


@pytest.fixture(scope='session', params=[11, 12])
def data_with_type(
    request: pytest.FixtureRequest,
    results: Dict[int, ResultItem],
    types: Dict[int, str],
) -> Tuple[BlockData, str]:
    return as_block_data(results[request.param]), types[request.param]


@pytest.fixture(scope='session', params=[1, 2, 3, 4, 5])
def search_result_with_results_and_type(
    request: pytest.FixtureRequest,
    types: Dict[int, str],
    results: Dict[int, ResultItem],
) -> Tuple[
    SearchResult[SearchItem],
    List[SearchItem],
    str,
]:
    result = as_search_item(results[request.param])
    return (
        SearchResult(
            types[request.param],
            TestSearchResult.total,
            TestSearchResult.per_page,
            TestSearchResult.order,
            [result],
        ),
        [result],
        types[request.param],
    )


@pytest.fixture(scope='session')
def custom_wave() -> CustomWave:
    return CustomWave(
        title=TestCustomWave.title,
        animation_url=TestCustomWave.animation_url,
        position=TestCustomWave.position,
        square_agent_animation=TestCustomWave.square_agent_animation,
    )


@pytest.fixture(scope='session')
def r_128() -> R128:
    return R128(TestR128.i, TestR128.tp, TestR128.important_secs)


@pytest.fixture(scope='session')
def lyrics_info() -> LyricsInfo:
    return LyricsInfo(TestLyricsInfo.has_available_sync_lyrics, TestLyricsInfo.has_available_text_lyrics)


@pytest.fixture(scope='session')
def stats() -> Stats:
    return Stats(TestStats.last_month_listeners, TestStats.last_month_listeners_delta)


@pytest.fixture(scope='session')
def pin_data_artist(cover: Cover, content_restrictions: ContentRestrictions) -> PinData:
    return PinData(
        id=TestPinData.id,
        name=TestPinData.name,
        cover=cover,
        content_restrictions=content_restrictions,
    )


@pytest.fixture(scope='session')
def pin_data_album(cover: Cover, content_restrictions: ContentRestrictions) -> PinData:
    return PinData(
        id=TestPinData.id,
        title=TestPinData.title,
        cover=cover,
        content_restrictions=content_restrictions,
    )


@pytest.fixture(scope='session')
def pin_data_playlist(cover: Cover) -> PinData:
    return PinData(
        uid=TestPinData.uid,
        kind=TestPinData.kind,
        playlist_uuid=TestPinData.playlist_uuid,
        title=TestPinData.title,
        cover=cover,
    )


@pytest.fixture(scope='session')
def pin_artist(pin_data_artist: PinData) -> Pin:
    return Pin(type=TestPin.type_artist, data=pin_data_artist)


@pytest.fixture(scope='session')
def pin_album(pin_data_album: PinData) -> Pin:
    return Pin(type=TestPin.type_album, data=pin_data_album)


@pytest.fixture(scope='session')
def pin_playlist(pin_data_playlist: PinData) -> Pin:
    return Pin(type=TestPin.type_playlist, data=pin_data_playlist)


@pytest.fixture(scope='session')
def pins_list(pin_artist: Pin) -> PinsList:
    return PinsList(
        pins=[pin_artist],
    )


@pytest.fixture(scope='session')
def presaves(album: Album) -> Presaves:
    return Presaves(
        upcoming_albums=[album],
        released_albums=[album],
    )


@pytest.fixture(scope='session')
def wave() -> Wave:
    return Wave(
        name=TestWave.name,
        description=TestWave.description,
        seeds=TestWave.seeds,
        station_id=TestWave.station_id,
        id_for_from=TestWave.id_for_from,
        type=TestWave.type,
    )


@pytest.fixture(scope='session')
def wave_agent_entity() -> WaveAgentEntity:
    return WaveAgentEntity(type=TestWaveAgentEntity.type)


@pytest.fixture(scope='session')
def wave_agent(cover: Cover, wave_agent_entity: WaveAgentEntity) -> WaveAgent:
    return WaveAgent(
        animation_uri=TestWaveAgent.animation_uri,
        cover=cover,
        entity=wave_agent_entity,
    )


@pytest.fixture(scope='session')
def similar_entity_data(wave: Wave, wave_agent: WaveAgent) -> SimilarEntityData:
    return SimilarEntityData(wave=wave, agent=wave_agent)


@pytest.fixture(scope='session')
def similar_entity_item(similar_entity_data: SimilarEntityData) -> SimilarEntityItem:
    return SimilarEntityItem(
        type=TestSimilarEntityItem.type,
        data=similar_entity_data,
    )


@pytest.fixture(scope='session')
def album_similar_entities(similar_entity_item: SimilarEntityItem) -> AlbumSimilarEntities:
    return AlbumSimilarEntities(
        items=[similar_entity_item],
    )


@pytest.fixture(scope='session')
def trailer_info(track: Track) -> TrailerInfo:
    return TrailerInfo(
        title=TestTrailerInfo.title,
        tracks=[track],
    )


@pytest.fixture(scope='session')
def album_trailer(album: Album, artist: Artist, trailer_info: TrailerInfo) -> AlbumTrailer:
    return AlbumTrailer(
        album=album,
        artists=[artist],
        trailer=trailer_info,
    )


@pytest.fixture(scope='session')
def foreign_agent() -> ForeignAgent:
    return ForeignAgent(
        reason=TestForeignAgent.reason,
        title=TestForeignAgent.title,
    )


@pytest.fixture(scope='session')
def disclaimer(foreign_agent: ForeignAgent) -> Disclaimer:
    return Disclaimer(
        foreign_agent=foreign_agent,
    )


@pytest.fixture(scope='session')
def experiment_detail_value() -> ExperimentDetailValue:
    value = ExperimentDetailValue(title=TestExperimentDetailValue.title)
    value.__dict__['enabled'] = TestExperimentDetailValue.enabled
    value.__dict__['delay'] = TestExperimentDetailValue.delay
    return value


@pytest.fixture(scope='session')
def experiment_detail(experiment_detail_value: ExperimentDetailValue) -> ExperimentDetail:
    return ExperimentDetail(group=TestExperimentDetail.group, value=experiment_detail_value)


@pytest.fixture(scope='session')
def experiments_details(experiment_detail: ExperimentDetail) -> ExperimentsDetails:
    return ExperimentsDetails(experiments={'TestExperiment': experiment_detail})


@pytest.fixture(scope='session')
def fade() -> Fade:
    return Fade(
        in_start=TestFade.in_start,
        in_stop=TestFade.in_stop,
        out_start=TestFade.out_start,
        out_stop=TestFade.out_stop,
    )


@pytest.fixture(scope='session')
def smart_preview_params(fade: Fade) -> SmartPreviewParams:
    return SmartPreviewParams(
        duration_ms=TestSmartPreviewParams.duration_ms,
        fade=fade,
    )


@pytest.fixture(scope='session')
def credit() -> Credit:
    return Credit(
        title=TestCredit.title,
        value=TestCredit.value,
    )


@pytest.fixture(scope='session')
def credits_(credit: Credit) -> Credits:
    return Credits(
        credits=[credit],
    )


@pytest.fixture(scope='session')
def file_download_info() -> FileDownloadInfo:
    return FileDownloadInfo(
        track_id=TestFileDownloadInfo.track_id,
        quality=TestFileDownloadInfo.quality,
        codec=TestFileDownloadInfo.codec,
        bitrate=TestFileDownloadInfo.bitrate,
        transport=TestFileDownloadInfo.transport,
        url=TestFileDownloadInfo.url,
        urls=TestFileDownloadInfo.urls,
        real_id=TestFileDownloadInfo.real_id,
        gain=TestFileDownloadInfo.gain,
        key=TestFileDownloadInfo.key,
    )


@pytest.fixture(scope='session')
def file_info(file_download_info: FileDownloadInfo) -> FileInfo:
    return FileInfo(download_info=file_download_info)


@pytest.fixture(scope='session')
def track_trailer(track: Track) -> TrackTrailer:
    return TrackTrailer(
        title=TestTrackTrailer.title,
        track=track,
    )


@pytest.fixture(scope='session')
def track_full_info(track: Track, artist: Artist) -> TrackFullInfo:
    return TrackFullInfo(
        track=track,
        similar_tracks=[track],
        also_in_albums=[track],
        aliases=TestTrackFullInfo.aliases,
        artists=[artist],
    )


@pytest.fixture(scope='session')
def artist_link() -> ArtistLink:
    return ArtistLink(TestArtistLink.title, TestArtistLink.subtitle, TestArtistLink.url, TestArtistLink.img_url)


@pytest.fixture(scope='session')
def artist_links_fixture(artist_link: ArtistLink) -> ArtistLinks:
    return ArtistLinks(
        links=[artist_link],
    )


@pytest.fixture(scope='session')
def artist_similar(artist: Artist) -> ArtistSimilar:
    return ArtistSimilar(
        artist=artist,
        similar_artists=[artist],
    )


@pytest.fixture(scope='session')
def music_history_item_id() -> MusicHistoryItemId:
    return MusicHistoryItemId(
        id=TestMusicHistoryItemId.id,
        track_id=TestMusicHistoryItemId.track_id,
        album_id=TestMusicHistoryItemId.album_id,
    )


@pytest.fixture(scope='session')
def music_history_context_full_model_album(album_without_tracks: Album, artist: Artist) -> MusicHistoryContextFullModel:
    return MusicHistoryContextFullModel(
        album=album_without_tracks,
        artists=[artist],
        available=TestMusicHistoryContextFullModel.available,
    )


@pytest.fixture(scope='session')
def music_history_context_full_model_artist(artist: Artist) -> MusicHistoryContextFullModel:
    return MusicHistoryContextFullModel(
        artist=artist,
        available=TestMusicHistoryContextFullModel.available,
    )


@pytest.fixture(scope='session')
def music_history_item_data_track(music_history_item_id: MusicHistoryItemId, track: Track) -> MusicHistoryItemData:
    return MusicHistoryItemData(
        item_id=music_history_item_id,
        full_model=track,
    )


@pytest.fixture(scope='session')
def music_history_item_data_context(
    music_history_item_id: MusicHistoryItemId, music_history_context_full_model_album: MusicHistoryContextFullModel
) -> MusicHistoryItemData:
    return MusicHistoryItemData(
        item_id=music_history_item_id,
        full_model=music_history_context_full_model_album,
    )


@pytest.fixture(scope='session')
def music_history_item_track(music_history_item_data_track: MusicHistoryItemData) -> MusicHistoryItem:
    return MusicHistoryItem(
        type=TestMusicHistoryItem.type_track,
        data=music_history_item_data_track,
    )


@pytest.fixture(scope='session')
def music_history_item_album(music_history_item_data_context: MusicHistoryItemData) -> MusicHistoryItem:
    return MusicHistoryItem(
        type=TestMusicHistoryItem.type_album,
        data=music_history_item_data_context,
    )


@pytest.fixture(scope='session')
def music_history_group(
    music_history_item_album: MusicHistoryItem, music_history_item_track: MusicHistoryItem
) -> MusicHistoryGroup:
    return MusicHistoryGroup(
        context=music_history_item_album,
        tracks=[music_history_item_track],
    )


@pytest.fixture(scope='session')
def music_history_tab(music_history_group: MusicHistoryGroup) -> MusicHistoryTab:
    return MusicHistoryTab(
        date=TestMusicHistoryTab.date,
        items=[music_history_group],
    )


@pytest.fixture(scope='session')
def music_history(music_history_tab: MusicHistoryTab) -> MusicHistory:
    return MusicHistory(
        history_tabs=[music_history_tab],
    )


@pytest.fixture(scope='session')
def music_history_items(music_history_item_track: MusicHistoryItem) -> MusicHistoryItems:
    return MusicHistoryItems(
        items=[music_history_item_track],
    )


@pytest.fixture(scope='session')
def artist_trailer_status() -> ArtistTrailerStatus:
    return ArtistTrailerStatus(
        available=TestArtistTrailerStatus.available,
    )


@pytest.fixture(scope='session')
def about_artist(artist: Artist, stats: Stats, artist_link: ArtistLink, cover: Cover) -> ArtistAbout:
    return ArtistAbout(
        artist=artist,
        stats=stats,
        description=TestArtistAbout.description,
        links=[artist_link],
        covers=[cover],
        artist_type=TestArtistAbout.artist_type,
    )


@pytest.fixture(scope='session')
def artist_clip_data(clip: Clip, artist: Artist) -> ArtistClipData:
    return ArtistClipData(
        clip=clip,
        artists=[artist],
    )


@pytest.fixture(scope='session')
def artist_clip_item(artist_clip_data: ArtistClipData) -> ArtistClipItem:
    return ArtistClipItem(
        type=TestArtistClipItem.type,
        data=artist_clip_data,
    )


@pytest.fixture(scope='session')
def artist_clips(artist_clip_item: ArtistClipItem, pager: Pager) -> ArtistClips:
    return ArtistClips(
        items=[artist_clip_item],
        pager=pager,
    )


@pytest.fixture(scope='session')
def artist_info(artist: Artist, stats: Stats, artist_trailer_status: ArtistTrailerStatus, cover: Cover) -> ArtistInfo:
    return ArtistInfo(
        artist=artist,
        likes_count=TestArtistInfo.likes_count,
        stats=stats,
        trailer=artist_trailer_status,
        covers=[cover],
        description=TestArtistInfo.description,
        artist_type=TestArtistInfo.artist_type,
    )


@pytest.fixture(scope='session')
def artist_trailer(artist: Artist, trailer_info: TrailerInfo) -> ArtistTrailer:
    return ArtistTrailer(
        artist=artist,
        trailer=trailer_info,
    )


@pytest.fixture(scope='session')
def skeleton_source() -> SkeletonSource:
    return SkeletonSource(
        uri=TestSkeletonSource.uri,
        count_web=TestSkeletonSource.count_web,
        count=TestSkeletonSource.count,
    )


@pytest.fixture(scope='session')
def skeleton_view_all_action() -> SkeletonViewAllAction:
    return SkeletonViewAllAction(
        deeplink=TestSkeletonViewAllAction.deeplink,
        weblink=TestSkeletonViewAllAction.weblink,
    )


@pytest.fixture(scope='session')
def skeleton_block_data(
    skeleton_source: SkeletonSource, skeleton_view_all_action: SkeletonViewAllAction
) -> SkeletonBlockData:
    return SkeletonBlockData(
        source=skeleton_source,
        title=TestSkeletonBlockData.title,
        show_policy=TestSkeletonBlockData.show_policy,
        view_all_action=skeleton_view_all_action,
    )


@pytest.fixture(scope='session')
def skeleton_block(skeleton_block_data: SkeletonBlockData) -> SkeletonBlock:
    return SkeletonBlock(
        id=TestSkeletonBlock.id,
        type=TestSkeletonBlock.type,
        data=skeleton_block_data,
    )


@pytest.fixture(scope='session')
def skeleton_tab(skeleton_block: SkeletonBlock) -> SkeletonTab:
    return SkeletonTab(
        id=TestSkeletonTab.id,
        title=TestSkeletonTab.title,
        blocks=[skeleton_block],
    )


@pytest.fixture(scope='session')
def artist_skeleton(skeleton_block: SkeletonBlock) -> ArtistSkeleton:
    return ArtistSkeleton(
        id=TestArtistSkeleton.id,
        title=TestArtistSkeleton.title,
        blocks=[skeleton_block],
    )


@pytest.fixture(scope='session')
def artist_donation_goal() -> ArtistDonationGoal:
    return ArtistDonationGoal(
        title=TestArtistDonationGoal.title,
    )


@pytest.fixture(scope='session')
def artist_donation_data(artist: Artist, artist_donation_goal: ArtistDonationGoal) -> ArtistDonationData:
    return ArtistDonationData(
        tip_url=TestArtistDonationData.tip_url,
        artist=artist,
        goal=artist_donation_goal,
    )


@pytest.fixture(scope='session')
def artist_donation_item(artist_donation_data: ArtistDonationData) -> ArtistDonationItem:
    return ArtistDonationItem(
        type=TestArtistDonationItem.type,
        data=artist_donation_data,
    )


@pytest.fixture(scope='session')
def artist_donations(artist_donation_item: ArtistDonationItem) -> ArtistDonations:
    return ArtistDonations(
        donations=[artist_donation_item],
    )


@pytest.fixture(scope='session')
def playlist_availability() -> PlaylistAvailability:
    return PlaylistAvailability(
        available=TestPlaylistAvailability.available,
    )


@pytest.fixture(scope='session')
def playlist_trailer(playlist: Playlist, trailer_info: TrailerInfo) -> PlaylistTrailer:
    return PlaylistTrailer(
        playlist=playlist,
        trailer=trailer_info,
        shareable=TestPlaylistTrailer.shareable,
    )


@pytest.fixture(scope='session')
def playlist_similar_entities(similar_entity_item: SimilarEntityItem) -> PlaylistSimilarEntities:
    return PlaylistSimilarEntities(
        items=[similar_entity_item],
    )


@pytest.fixture(scope='session')
def playlists_list(playlist: Playlist) -> PlaylistsList:
    return PlaylistsList(
        playlists=[playlist],
    )


@pytest.fixture(scope='session')
def metatag_title() -> MetatagTitle:
    return MetatagTitle(title=TestMetatagTitle.title, full_title=TestMetatagTitle.full_title)


@pytest.fixture(scope='session')
def metatag_sort_by_value() -> MetatagSortByValue:
    return MetatagSortByValue(
        value=TestMetatagSortByValue.value,
        title=TestMetatagSortByValue.title,
        active=TestMetatagSortByValue.active,
    )


@pytest.fixture(scope='session')
def metatag_leaf_nested() -> MetatagLeaf:
    return MetatagLeaf(tag='Спокойная музыка', title='Спокойное')


@pytest.fixture(scope='session')
def metatag_leaf(metatag_leaf_nested: MetatagLeaf) -> MetatagLeaf:
    return MetatagLeaf(
        tag=TestMetatagLeaf.tag,
        title=TestMetatagLeaf.title,
        leaves=[metatag_leaf_nested],
    )


@pytest.fixture(scope='session')
def metatag_tree(metatag_leaf: MetatagLeaf) -> MetatagTree:
    return MetatagTree(
        title=TestMetatagTree.title,
        navigation_id=TestMetatagTree.navigation_id,
        leaves=[metatag_leaf],
    )


@pytest.fixture(scope='session')
def metatags(metatag_tree: MetatagTree) -> Metatags:
    return Metatags(trees=[metatag_tree])


@pytest.fixture(scope='session')
def metatag(
    metatag_title: MetatagTitle,
    artist: Artist,
    album: Album,
    playlist: Playlist,
    metatag_sort_by_value: MetatagSortByValue,
) -> Metatag:
    return Metatag(
        id=TestMetatag.id,
        cover_uri=TestMetatag.cover_uri,
        color=TestMetatag.color,
        title=metatag_title,
        liked=TestMetatag.liked,
        station_id=TestMetatag.station_id,
        custom_wave_animation_url=TestMetatag.custom_wave_animation_url,
        artists=[artist],
        albums=[album],
        playlists=[playlist],
        tracks_sort_by_values=[metatag_sort_by_value],
        albums_sort_by_values=[metatag_sort_by_value],
        playlists_sort_by_values=[metatag_sort_by_value],
    )


@pytest.fixture(scope='session')
def metatag_artist_entry(artist: Artist, track: Track) -> MetatagArtistEntry:
    return MetatagArtistEntry(artist=artist, popular_tracks=[track])


@pytest.fixture(scope='session')
def metatag_artists(
    metatag_title: MetatagTitle,
    metatag_artist_entry: MetatagArtistEntry,
    pager: Pager,
    metatag_sort_by_value: MetatagSortByValue,
) -> MetatagArtists:
    return MetatagArtists(
        id=TestMetatagArtists.id,
        cover_uri=TestMetatagArtists.cover_uri,
        color=TestMetatagArtists.color,
        title=metatag_title,
        station_id=TestMetatagArtists.station_id,
        pager=pager,
        artists=[metatag_artist_entry],
        sort_by_values=[metatag_sort_by_value],
    )


@pytest.fixture(scope='session')
def metatag_albums(
    metatag_title: MetatagTitle, album: Album, pager: Pager, metatag_sort_by_value: MetatagSortByValue
) -> MetatagAlbums:
    return MetatagAlbums(
        id=TestMetatagAlbums.id,
        cover_uri=TestMetatagAlbums.cover_uri,
        color=TestMetatagAlbums.color,
        title=metatag_title,
        station_id=TestMetatagAlbums.station_id,
        pager=pager,
        albums=[album],
        sort_by_values=[metatag_sort_by_value],
    )


@pytest.fixture(scope='session')
def metatag_playlists(
    metatag_title: MetatagTitle, playlist: Playlist, pager: Pager, metatag_sort_by_value: MetatagSortByValue
) -> MetatagPlaylists:
    return MetatagPlaylists(
        id=TestMetatagPlaylists.id,
        cover_uri=TestMetatagPlaylists.cover_uri,
        color=TestMetatagPlaylists.color,
        title=metatag_title,
        station_id=TestMetatagPlaylists.station_id,
        pager=pager,
        playlists=[playlist],
        sort_by_values=[metatag_sort_by_value],
    )


@pytest.fixture(scope='session')
def rotor_seed() -> RotorSeed:
    return RotorSeed(TestRotorSeed.type, TestRotorSeed.tag, TestRotorSeed.value)


@pytest.fixture(scope='session')
def track_parameters(fade: Fade) -> TrackParameters:
    return TrackParameters(
        TestTrackParameters.bpm,
        TestTrackParameters.energy,
        TestTrackParameters.hue,
        TestTrackParameters.user_collection_hue,
        fade,
    )


@pytest.fixture(scope='session')
def rotor_session(sequence: Sequence, rotor_seed: RotorSeed, wave: Wave) -> RotorSession:
    return RotorSession(
        TestRotorSession.radio_session_id,
        TestRotorSession.batch_id,
        TestRotorSession.pumpkin,
        [sequence],
        [rotor_seed],
        rotor_seed,
        TestRotorSession.terminated,
        wave,
        TestRotorSession.offline_recommender_data,
        TestRotorSession.interactive,
    )


@pytest.fixture(scope='session')
def rotor_session_tracks(sequence: Sequence) -> RotorSessionTracks:
    return RotorSessionTracks(
        TestRotorSessionTracks.batch_id,
        TestRotorSessionTracks.pumpkin,
        [sequence],
        TestRotorSessionTracks.terminated,
        TestRotorSessionTracks.unknown_session,
        TestRotorSessionTracks.offline_recommender_data,
    )


@pytest.fixture(scope='session')
def session_playable() -> SessionPlayable:
    return SessionPlayable(TestSessionPlayable.type, TestSessionPlayable.track_id, TestSessionPlayable.id)


@pytest.fixture(scope='session')
def session_event(session_playable: SessionPlayable) -> SessionEvent:
    return SessionEvent(
        TestSessionEvent.type,
        TestSessionEvent.timestamp,
        TestSessionEvent.track_id,
        TestSessionEvent.total_played_seconds,
        session_playable,
    )


@pytest.fixture(scope='session')
def session_feedback(session_event: SessionEvent) -> SessionFeedback:
    return SessionFeedback(session_event, TestSessionFeedback.batch_id, TestSessionFeedback.from_)


@pytest.fixture(scope='session')
def session_feedbacks(session_feedback: SessionFeedback) -> SessionFeedbacks:
    return SessionFeedbacks(TestSessionFeedbacks.session_id, [session_feedback])


@pytest.fixture(scope='session')
def combined_session_item(clip: Clip) -> CombinedSessionItem:
    return CombinedSessionItem(TestCombinedSessionItem.type, clip)


@pytest.fixture(scope='session')
def combined_session(combined_session_item: CombinedSessionItem) -> CombinedSession:
    return CombinedSession(
        TestCombinedSession.session_id,
        TestCombinedSession.batch_id,
        TestCombinedSession.pumpkin,
        [combined_session_item],
    )


@pytest.fixture(scope='session')
def combined_session_landing(combined_session_item: CombinedSessionItem) -> CombinedSessionLanding:
    return CombinedSessionLanding(
        TestCombinedSessionLanding.title,
        TestCombinedSessionLanding.description,
        TestCombinedSessionLanding.button,
        [combined_session_item],
    )


@pytest.fixture(scope='session')
def combined_session_queue_item() -> CombinedSessionQueueItem:
    return CombinedSessionQueueItem(TestCombinedSessionQueueItem.type, TestCombinedSessionQueueItem.id)


@pytest.fixture(scope='session')
def generative_stream_info() -> GenerativeStreamInfo:
    return GenerativeStreamInfo(TestGenerativeStreamInfo.id, TestGenerativeStreamInfo.url)


@pytest.fixture(scope='session')
def generative_stream_data(cover_derived_colors: CoverDerivedColors) -> GenerativeStreamData:
    return GenerativeStreamData(
        TestGenerativeStreamData.title,
        TestGenerativeStreamData.subtitle,
        TestGenerativeStreamData.background_color,
        cover_derived_colors,
        TestGenerativeStreamData.image_url,
        TestGenerativeStreamData.video_cover_uri,
        TestGenerativeStreamData.explanations,
    )


@pytest.fixture(scope='session')
def generative_stream(
    generative_stream_data: GenerativeStreamData, generative_stream_info: GenerativeStreamInfo
) -> GenerativeStream:
    return GenerativeStream(generative_stream_data, TestGenerativeStream.version, generative_stream_info)


@pytest.fixture(scope='session')
def generative_stream_feedback() -> GenerativeStreamFeedback:
    return GenerativeStreamFeedback(TestGenerativeStreamFeedback.reload_stream, TestGenerativeStreamFeedback.not_paused)


@pytest.fixture(scope='session')
def wave_default_station() -> WaveDefaultStation:
    return WaveDefaultStation(
        TestWaveDefaultStation.station_id,
        TestWaveDefaultStation.title,
        TestWaveDefaultStation.rup_title,
        TestWaveDefaultStation.rup_description,
    )


@pytest.fixture(scope='session')
def wave_settings_block(station: Station) -> WaveSettingsBlock:
    return WaveSettingsBlock(TestWaveSettingsBlock.type, [station])


@pytest.fixture(scope='session')
def wave_settings(
    wave_default_station: WaveDefaultStation, wave_settings_block: WaveSettingsBlock, restrictions: Restrictions
) -> WaveSettings:
    return WaveSettings(wave_default_station, [wave_settings_block], restrictions)


@pytest.fixture(scope='session')
def album_trailer_status() -> AlbumTrailerStatus:
    return AlbumTrailerStatus(available=TestAlbumTrailerStatus.available)


@pytest.fixture(scope='session')
def artist_donation_info() -> ArtistDonationInfo:
    return ArtistDonationInfo(title=TestArtistDonationInfo.title, url=TestArtistDonationInfo.url)


@pytest.fixture(scope='session')
def artist_deprecation() -> ArtistDeprecation:
    return ArtistDeprecation(target_artist_id=TestArtistDeprecation.target_artist_id)


@pytest.fixture(scope='session')
def artist_extra_action() -> ArtistExtraAction:
    return ArtistExtraAction(
        type=TestArtistExtraAction.type,
        title=TestArtistExtraAction.title,
        color=TestArtistExtraAction.color,
        url=TestArtistExtraAction.url,
        view_browser=TestArtistExtraAction.view_browser,
    )


@pytest.fixture(scope='session')
def made_for_user(case_forms: CaseForms) -> MadeForUser:
    return MadeForUser(is_made_for_user=TestMadeForUser.is_made_for_user, case_forms=case_forms)


@pytest.fixture(scope='session')
def search_banner() -> SearchBanner:
    return SearchBanner(
        text=TestSearchBanner.text,
        text_for_search=TestSearchBanner.text_for_search,
        url=TestSearchBanner.url,
        url_scheme=TestSearchBanner.url_scheme,
        text_color=TestSearchBanner.text_color,
        text_background_color=TestSearchBanner.text_background_color,
        image_url=TestSearchBanner.image_url,
    )


@pytest.fixture(scope='session')
def upcoming_album(artist_without_tracks: Artist, content_restrictions: ContentRestrictions) -> UpcomingAlbum:
    return UpcomingAlbum(
        id=TestUpcomingAlbum.id,
        title=TestUpcomingAlbum.title,
        type=TestUpcomingAlbum.type,
        release_date=TestUpcomingAlbum.release_date,
        milliseconds_until_release=TestUpcomingAlbum.milliseconds_until_release,
        cover_uri=TestUpcomingAlbum.cover_uri,
        presaved=TestUpcomingAlbum.presaved,
        artists=[artist_without_tracks],
        content_restrictions=content_restrictions,
        content_warning=TestUpcomingAlbum.content_warning,
    )


@pytest.fixture(scope='session')
def wave_id() -> WaveId:
    return WaveId(
        seeds=TestWaveId.seeds,
    )


@pytest.fixture(scope='session')
def wave_batch_item(wave_id: WaveId, similar_entity_data: SimilarEntityData) -> WaveBatchItem:
    return WaveBatchItem(
        wave_id=wave_id,
        wave=similar_entity_data,
    )


@pytest.fixture(scope='session')
def wave_batch_error(wave_id: WaveId) -> WaveBatchError:
    return WaveBatchError(
        wave_id=wave_id,
        error=TestWaveBatchError.error,
    )


@pytest.fixture(scope='session')
def wave_batch(wave_batch_item: WaveBatchItem, wave_batch_error: WaveBatchError) -> WaveBatch:
    return WaveBatch(
        waves=[wave_batch_item],
        errors=[wave_batch_error],
    )


@pytest.fixture(scope='session')
def wave_share(similar_entity_data: SimilarEntityData) -> WaveShare:
    return WaveShare(
        data=similar_entity_data,
    )


@pytest.fixture(scope='session')
def wave_share_link() -> WaveShareLink:
    return WaveShareLink(
        share_id=TestWaveShareLink.share_id,
    )


@pytest.fixture(scope='session')
def wave_colors() -> WaveColors:
    return WaveColors(
        average=TestWaveColors.average,
        wave_text=TestWaveColors.wave_text,
    )


@pytest.fixture(scope='session')
def wave_button(wave_colors: WaveColors, wave_agent: WaveAgent) -> WaveButton:
    return WaveButton(
        title=TestWaveButton.title,
        header=TestWaveButton.header,
        animation_url=TestWaveButton.animation_url,
        background_image_url=TestWaveButton.background_image_url,
        station_id=TestWaveButton.station_id,
        seeds=TestWaveButton.seeds,
        colors=wave_colors,
        agent=wave_agent,
    )


@pytest.fixture(scope='session')
def wave_animations() -> WaveAnimations:
    return WaveAnimations(
        collection_animation=TestWaveAnimations.collection_animation,
        personal_playlists_animation=TestWaveAnimations.personal_playlists_animation,
        personal_background_image_url=TestWaveAnimations.personal_background_image_url,
        square_agent_animation=TestWaveAnimations.square_agent_animation,
        circle_agent_animation=TestWaveAnimations.circle_agent_animation,
    )


@pytest.fixture(scope='session')
def wave_room_member(cover: Cover) -> WaveRoomMember:
    return WaveRoomMember(
        uid=TestWaveRoomMember.uid,
        name=TestWaveRoomMember.name,
        cover=cover,
        status=TestWaveRoomMember.status,
    )


@pytest.fixture(scope='session')
def wave_room(wave_room_member: WaveRoomMember, wave: Wave) -> WaveRoom:
    return WaveRoom(
        id=TestWaveRoom.id,
        name=TestWaveRoom.name,
        owner=wave_room_member,
        members=[wave_room_member],
        wave=wave,
        status=TestWaveRoom.status,
        timestamp=TestWaveRoom.timestamp,
    )


@pytest.fixture(scope='session')
def wave_room_reference() -> WaveRoomReference:
    return WaveRoomReference(
        room_id=TestWaveRoomReference.room_id,
    )


@pytest.fixture(scope='session')
def collection_wave_data(wave: Wave, wave_agent: WaveAgent, wave_room: WaveRoom) -> CollectionWaveData:
    return CollectionWaveData(
        wave=wave,
        agent=wave_agent,
        room=wave_room,
    )


@pytest.fixture(scope='session')
def collection_wave_item(collection_wave_data: CollectionWaveData) -> CollectionWaveItem:
    return CollectionWaveItem(
        type=TestCollectionWaveItem.type,
        data=collection_wave_data,
    )


@pytest.fixture(scope='session')
def collection_waves(collection_wave_item: CollectionWaveItem) -> CollectionWaves:
    return CollectionWaves(
        content=[collection_wave_item],
        next_page_token=TestCollectionWaves.next_page_token,
    )


@pytest.fixture(scope='session')
def rotor_session_info(wave: Wave) -> RotorSessionInfo:
    return RotorSessionInfo(
        id=TestRotorSessionInfo.id,
        session_type=TestRotorSessionInfo.session_type,
        original_seeds=TestRotorSessionInfo.original_seeds,
        accepted_seeds=TestRotorSessionInfo.accepted_seeds,
        description_seed=TestRotorSessionInfo.description_seed,
        wave=wave,
        terminated=TestRotorSessionInfo.terminated,
        incognito=TestRotorSessionInfo.incognito,
        child=TestRotorSessionInfo.child,
        allow_explicit=TestRotorSessionInfo.allow_explicit,
        created_at=TestRotorSessionInfo.created_at,
        last_access=TestRotorSessionInfo.last_access,
    )


@pytest.fixture(scope='session')
def rotor_cached_track() -> RotorCachedTrack:
    return RotorCachedTrack(
        id=TestRotorCachedTrack.id,
        timestamp=TestRotorCachedTrack.timestamp,
    )


@pytest.fixture(scope='session')
def rotor_cache_interval() -> RotorCacheInterval:
    return RotorCacheInterval(
        start=TestRotorCacheInterval.start,
        end=TestRotorCacheInterval.end,
        time_zone=TestRotorCacheInterval.time_zone,
    )


@pytest.fixture(scope='session')
def rotor_cache_recommendation(rotor_cache_interval: RotorCacheInterval) -> RotorCacheRecommendation:
    return RotorCacheRecommendation(
        tracks_to_add=TestRotorCacheRecommendation.tracks_to_add,
        tracks_to_delete=TestRotorCacheRecommendation.tracks_to_delete,
        download_intervals=[rotor_cache_interval],
        next_request_time=TestRotorCacheRecommendation.next_request_time,
        program_data=TestRotorCacheRecommendation.program_data,
    )


@pytest.fixture(scope='session')
def rotor_offline_recommender() -> RotorOfflineRecommender:
    return RotorOfflineRecommender(
        offline_recommender_source=TestRotorOfflineRecommender.offline_recommender_source,
    )


@pytest.fixture(scope='session')
def radio_region() -> RadioRegion:
    return RadioRegion(
        slug=TestRadioRegion.slug,
        name=TestRadioRegion.name,
        comment=TestRadioRegion.comment,
        is_pinned=TestRadioRegion.is_pinned,
    )


@pytest.fixture(scope='session')
def radio_regions(radio_region: RadioRegion) -> RadioRegions:
    return RadioRegions(
        regions=[radio_region],
    )


@pytest.fixture(scope='session')
def radio_user_region(radio_region: RadioRegion) -> RadioUserRegion:
    return RadioUserRegion(
        region=radio_region,
    )


@pytest.fixture(scope='session')
def wizard_status() -> WizardStatus:
    return WizardStatus(
        need_to_pass_wizard=TestWizardStatus.need_to_pass_wizard,
        need_to_pass_on_relogin=TestWizardStatus.need_to_pass_on_relogin,
        need_to_pass_on_tabs=TestWizardStatus.need_to_pass_on_tabs,
    )


@pytest.fixture(scope='session')
def wizard_coordinate() -> WizardCoordinate:
    return WizardCoordinate(
        x=TestWizardCoordinate.x,
        y=TestWizardCoordinate.y,
    )


@pytest.fixture(scope='session')
def wizard_artist(cover: Cover, wizard_coordinate: WizardCoordinate, wizard_genre: WizardGenre) -> WizardArtist:
    return WizardArtist(
        id=TestWizardArtist.id,
        name=TestWizardArtist.name,
        cover=cover,
        coordinate=wizard_coordinate,
        genres=[wizard_genre],
        has_trailer=TestWizardArtist.has_trailer,
    )


@pytest.fixture(scope='session')
def wizard_selected_artist(wizard_coordinate: WizardCoordinate) -> WizardSelectedArtist:
    return WizardSelectedArtist(
        id=TestWizardSelectedArtist.id,
        coordinate=wizard_coordinate,
    )


@pytest.fixture(scope='session')
def wizard_genre() -> WizardGenre:
    return WizardGenre(
        id=TestWizardGenre.id,
        title=TestWizardGenre.title,
    )


@pytest.fixture(scope='session')
def wizard_progress() -> WizardProgress:
    return WizardProgress(
        text=TestWizardProgress.text,
        type=TestWizardProgress.type,
        min_artists_for_passed_wizard=TestWizardProgress.min_artists_for_passed_wizard,
        count_of_liked_artists=TestWizardProgress.count_of_liked_artists,
        upper_bound_of_likes=TestWizardProgress.upper_bound_of_likes,
        pass_bound_of_likes=TestWizardProgress.pass_bound_of_likes,
        wizard_finished=TestWizardProgress.wizard_finished,
    )


@pytest.fixture(scope='session')
def wizard_initial_artists(
    wizard_artist: WizardArtist, wizard_genre: WizardGenre, wizard_progress: WizardProgress
) -> WizardInitialArtists:
    return WizardInitialArtists(
        artists=[wizard_artist],
        genres=[wizard_genre],
        liked_artists=TestWizardInitialArtists.liked_artists,
        progress=wizard_progress,
        pumpkin=TestWizardInitialArtists.pumpkin,
    )


@pytest.fixture(scope='session')
def wizard_similar_artists(
    wizard_artist: WizardArtist, wizard_genre: WizardGenre, wizard_progress: WizardProgress
) -> WizardSimilarArtists:
    return WizardSimilarArtists(
        artists=[wizard_artist],
        liked_artists=TestWizardSimilarArtists.liked_artists,
        progress=wizard_progress,
        pumpkin=TestWizardSimilarArtists.pumpkin,
        genres=[wizard_genre],
    )


@pytest.fixture(scope='session')
def wizard_likes(wizard_progress: WizardProgress) -> WizardLikes:
    return WizardLikes(
        liked_artists=TestWizardLikes.liked_artists,
        progress=wizard_progress,
    )


@pytest.fixture(scope='session')
def account_about() -> AccountAbout:
    return AccountAbout(
        uid=TestAccountAbout.uid,
        login=TestAccountAbout.login,
        email=TestAccountAbout.email,
        public_id=TestAccountAbout.public_id,
        public_name=TestAccountAbout.public_name,
        avatar_id=TestAccountAbout.avatar_id,
        has_plus=TestAccountAbout.has_plus,
        has_music_subscription=TestAccountAbout.has_music_subscription,
        is_child=TestAccountAbout.is_child,
        service_available=TestAccountAbout.service_available,
        geo_region_iso=TestAccountAbout.geo_region_iso,
        user_session_region_iso=TestAccountAbout.user_session_region_iso,
        options=TestAccountAbout.options,
    )


@pytest.fixture(scope='session')
def family_invite_info() -> FamilyInviteInfo:
    return FamilyInviteInfo(
        name=TestFamilyInviteInfo.name,
        avatar_url=TestFamilyInviteInfo.avatar_url,
        has_plus=TestFamilyInviteInfo.has_plus,
    )


@pytest.fixture(scope='session')
def album_related_content_block(album: Album) -> AlbumRelatedContentBlock:
    return AlbumRelatedContentBlock(
        id=TestAlbumRelatedContentBlock.id,
        type=TestAlbumRelatedContentBlock.type,
        title=TestAlbumRelatedContentBlock.title,
        albums=[album],
        author_ids=TestAlbumRelatedContentBlock.author_ids,
        category_id=TestAlbumRelatedContentBlock.category_id,
    )


@pytest.fixture(scope='session')
def album_related_content(album_related_content_block: AlbumRelatedContentBlock) -> AlbumRelatedContent:
    return AlbumRelatedContent(
        blocks=[album_related_content_block],
    )


@pytest.fixture(scope='session')
def external_streaming_service() -> ExternalStreamingService:
    return ExternalStreamingService(
        name=TestExternalStreamingService.name,
        logo_url=TestExternalStreamingService.logo_url,
    )


@pytest.fixture(scope='session')
def external_streaming_link(external_streaming_service: ExternalStreamingService) -> ExternalStreamingLink:
    return ExternalStreamingLink(
        service=external_streaming_service,
        url=TestExternalStreamingLink.url,
    )


@pytest.fixture(scope='session')
def external_streaming_links(external_streaming_link: ExternalStreamingLink) -> ExternalStreamingLinks:
    return ExternalStreamingLinks(
        album_id=TestExternalStreamingLinks.album_id,
        links=[external_streaming_link],
    )


@pytest.fixture(scope='session')
def artist_familiar_wave(track: Track) -> ArtistFamiliarWave:
    return ArtistFamiliarWave(
        track_count=TestArtistFamiliarWave.track_count,
        tracks=[track],
    )


@pytest.fixture(scope='session')
def artist_familiar_collection(track: Track, album: Album) -> ArtistFamiliarCollection:
    return ArtistFamiliarCollection(
        track_count=TestArtistFamiliarCollection.track_count,
        album_count=TestArtistFamiliarCollection.album_count,
        tracks=[track],
        albums=[album],
    )


@pytest.fixture(scope='session')
def artist_familiar_you(
    artist_familiar_wave: ArtistFamiliarWave, artist_familiar_collection: ArtistFamiliarCollection
) -> ArtistFamiliarYou:
    return ArtistFamiliarYou(
        wave=artist_familiar_wave,
        collection=artist_familiar_collection,
    )


@pytest.fixture(scope='session')
def artist_player_info(artist: Artist, stats: Stats, artist_donation_data: ArtistDonationData) -> ArtistPlayerInfo:
    return ArtistPlayerInfo(
        artist=artist,
        stats=stats,
        description=TestArtistPlayerInfo.description,
        donation=artist_donation_data,
    )


@pytest.fixture(scope='session')
def artists_player_info(artist_player_info: ArtistPlayerInfo) -> ArtistsPlayerInfo:
    return ArtistsPlayerInfo(
        items=[artist_player_info],
    )


@pytest.fixture(scope='session')
def similar_artist_data(artist: Artist, artist_trailer_status: ArtistTrailerStatus) -> SimilarArtistData:
    return SimilarArtistData(
        artist=artist,
        trailer=artist_trailer_status,
    )


@pytest.fixture(scope='session')
def similar_artist_item(similar_artist_data: SimilarArtistData) -> SimilarArtistItem:
    return SimilarArtistItem(
        type=TestSimilarArtistItem.type,
        data=similar_artist_data,
    )


@pytest.fixture(scope='session')
def similar_artists_block(similar_artist_item: SimilarArtistItem) -> SimilarArtistsBlock:
    return SimilarArtistsBlock(
        items=[similar_artist_item],
    )


@pytest.fixture(scope='session')
def concert_details(concert_feed_item: ConcertFeedItem) -> ConcertDetails:
    return ConcertDetails(
        title=TestConcertDetails.title,
        items=[concert_feed_item],
    )


@pytest.fixture(scope='session')
def artist_with_concerts(concert_feed_item_data: ConcertFeedItemData) -> ArtistWithConcerts:
    return ArtistWithConcerts(
        artist_id=TestArtistWithConcerts.artist_id,
        concerts=[concert_feed_item_data],
    )


@pytest.fixture(scope='session')
def artists_with_concerts(artist_with_concerts: ArtistWithConcerts) -> ArtistsWithConcerts:
    return ArtistsWithConcerts(
        items=[artist_with_concerts],
    )


@pytest.fixture(scope='session')
def disclaimer_details() -> DisclaimerDetails:
    return DisclaimerDetails(
        text=TestDisclaimerDetails.text,
        url=TestDisclaimerDetails.url,
    )


@pytest.fixture(scope='session')
def disclaimer_info(disclaimer_details: DisclaimerDetails) -> DisclaimerInfo:
    return DisclaimerInfo(
        id=TestDisclaimerInfo.id,
        type=TestDisclaimerInfo.type,
        reason=TestDisclaimerInfo.reason,
        title=TestDisclaimerInfo.title,
        description=TestDisclaimerInfo.description,
        details=disclaimer_details,
    )


@pytest.fixture(scope='session')
def playlist_search_tracks() -> PlaylistSearchTracks:
    return PlaylistSearchTracks(
        playlist_track_ids=TestPlaylistSearchTracks.playlist_track_ids,
        suggested_track_ids=TestPlaylistSearchTracks.suggested_track_ids,
    )


@pytest.fixture(scope='session')
def div_layout() -> DivLayout:
    return DivLayout(
        card=TestDivLayout.card,
        templates=TestDivLayout.templates,
    )


@pytest.fixture(scope='session')
def dynamic_page_screen(div_layout: DivLayout) -> DynamicPageScreen:
    return DynamicPageScreen(
        layout=TestDynamicPageScreen.layout,
        div=div_layout,
    )


@pytest.fixture(scope='session')
def dynamic_page_action() -> DynamicPageAction:
    return DynamicPageAction(
        id=TestDynamicPageAction.id,
        type=TestDynamicPageAction.type,
        value=TestDynamicPageAction.value,
        communication_id=TestDynamicPageAction.communication_id,
    )


@pytest.fixture(scope='session')
def dynamic_page_button(dynamic_page_action: DynamicPageAction) -> DynamicPageButton:
    return DynamicPageButton(
        text=TestDynamicPageButton.text,
        text_color=TestDynamicPageButton.text_color,
        color=TestDynamicPageButton.color,
        action=dynamic_page_action,
    )


@pytest.fixture(scope='session')
def dynamic_page_content(dynamic_page_button: DynamicPageButton) -> DynamicPageContent:
    return DynamicPageContent(
        title=TestDynamicPageContent.title,
        text=TestDynamicPageContent.text,
        title_color=TestDynamicPageContent.title_color,
        text_color=TestDynamicPageContent.text_color,
        bg_url=TestDynamicPageContent.bg_url,
        bg_url_large=TestDynamicPageContent.bg_url_large,
        bg_color=TestDynamicPageContent.bg_color,
        image_url=TestDynamicPageContent.image_url,
        logo_url=TestDynamicPageContent.logo_url,
        buttons=[dynamic_page_button],
        is_modal=TestDynamicPageContent.is_modal,
        with_shadow=TestDynamicPageContent.with_shadow,
        close_action_id=TestDynamicPageContent.close_action_id,
        disclaimer=TestDynamicPageContent.disclaimer,
        disclaimer_color=TestDynamicPageContent.disclaimer_color,
        adv_disclaimer=TestDynamicPageContent.adv_disclaimer,
        card=TestDynamicPageContent.card,
        templates=TestDynamicPageContent.templates,
    )


@pytest.fixture(scope='session')
def dynamic_page_trigger_meta() -> DynamicPageTriggerMeta:
    return DynamicPageTriggerMeta(
        notification_id=TestDynamicPageTriggerMeta.notification_id,
        ui_type=TestDynamicPageTriggerMeta.ui_type,
        has_tab_dot=TestDynamicPageTriggerMeta.has_tab_dot,
        show_after=TestDynamicPageTriggerMeta.show_after,
        show_before=TestDynamicPageTriggerMeta.show_before,
        my_vibe_launch_communication_delay_ms=TestDynamicPageTriggerMeta.my_vibe_launch_communication_delay_ms,
        is_one_time_communication=TestDynamicPageTriggerMeta.is_one_time_communication,
        mission_control=TestDynamicPageTriggerMeta.mission_control,
    )


@pytest.fixture(scope='session')
def dynamic_page_trigger(
    dynamic_page_content: DynamicPageContent, dynamic_page_trigger_meta: DynamicPageTriggerMeta
) -> DynamicPageTrigger:
    return DynamicPageTrigger(
        screen_id=TestDynamicPageTrigger.screen_id,
        feedback_token=TestDynamicPageTrigger.feedback_token,
        anchor_id=TestDynamicPageTrigger.anchor_id,
        data=dynamic_page_content,
        div=dynamic_page_content,
        meta=dynamic_page_trigger_meta,
    )


@pytest.fixture(scope='session')
def dynamic_page_anchor(dynamic_page_trigger: DynamicPageTrigger) -> DynamicPageAnchor:
    return DynamicPageAnchor(
        anchor_id=TestDynamicPageAnchor.anchor_id,
        triggers=[dynamic_page_trigger],
    )


@pytest.fixture(scope='session')
def dynamic_page_triggers(dynamic_page_anchor: DynamicPageAnchor) -> DynamicPageTriggers:
    return DynamicPageTriggers(
        triggers=[dynamic_page_anchor],
    )


@pytest.fixture(scope='session')
def main_page_image() -> MainPageImage:
    return MainPageImage(
        url=TestMainPageImage.url,
    )


@pytest.fixture(scope='session')
def main_page_animation() -> MainPageAnimation:
    return MainPageAnimation(
        url=TestMainPageAnimation.url,
        repeat_mode=TestMainPageAnimation.repeat_mode,
        launch_policy=TestMainPageAnimation.launch_policy,
    )


@pytest.fixture(scope='session')
def main_page_cover(main_page_image: MainPageImage, main_page_animation: MainPageAnimation) -> MainPageCover:
    return MainPageCover(
        image=main_page_image,
        animation=main_page_animation,
    )


@pytest.fixture(scope='session')
def main_page_label() -> MainPageLabel:
    return MainPageLabel(
        text=TestMainPageLabel.text,
        color=TestMainPageLabel.color,
    )


@pytest.fixture(scope='session')
def main_page_action() -> MainPageAction:
    return MainPageAction(
        deeplink=TestMainPageAction.deeplink,
        weblink=TestMainPageAction.weblink,
    )


@pytest.fixture(scope='session')
def main_page_communication(
    main_page_cover: MainPageCover, main_page_label: MainPageLabel, main_page_action: MainPageAction
) -> MainPageCommunication:
    return MainPageCommunication(
        cover=main_page_cover,
        label=main_page_label,
        action=main_page_action,
    )


@pytest.fixture(scope='session')
def splash_screen_data(div_layout: DivLayout) -> SplashScreenData:
    return SplashScreenData(
        div=div_layout,
    )


@pytest.fixture(scope='session')
def splash_screen_rule() -> SplashScreenRule:
    return SplashScreenRule(
        type=TestSplashScreenRule.type,
        timeout_ms=TestSplashScreenRule.timeout_ms,
    )


@pytest.fixture(scope='session')
def splash_screen(splash_screen_data: SplashScreenData, splash_screen_rule: SplashScreenRule) -> SplashScreen:
    return SplashScreen(
        screen_id=TestSplashScreen.screen_id,
        data=splash_screen_data,
        rule=splash_screen_rule,
        duration_ms=TestSplashScreen.duration_ms,
        is_vibration_enabled=TestSplashScreen.is_vibration_enabled,
    )


@pytest.fixture(scope='session')
def promo_code_activation() -> PromoCodeActivation:
    return PromoCodeActivation(
        variant_tag=TestPromoCodeActivation.variant_tag,
        status=TestPromoCodeActivation.status,
        error_code=TestPromoCodeActivation.error_code,
        error_description=TestPromoCodeActivation.error_description,
        error_is_retryable=TestPromoCodeActivation.error_is_retryable,
    )


@pytest.fixture(scope='session')
def like_album(album: Album) -> Like:
    return Like(type='album', timestamp='2024-01-01T12:00:00.000Z', album=album)


@pytest.fixture(scope='session')
def like_artist(artist: Artist) -> Like:
    return Like(type='artist', timestamp='2024-01-01T12:00:00.000Z', artist=artist)


@pytest.fixture(scope='session')
def play() -> Play:
    return Play(
        from_=TestPlay.from_,
        play_id=TestPlay.play_id,
        track_id=TestPlay.track_id,
        album_id=TestPlay.album_id,
        playlist_id=TestPlay.playlist_id,
        timestamp=TestPlay.timestamp,
        start_timestamp=TestPlay.start_timestamp,
        total_played_seconds=TestPlay.total_played_seconds,
        start_position_seconds=TestPlay.start_position_seconds,
        end_position_seconds=TestPlay.end_position_seconds,
        track_length_seconds=TestPlay.track_length_seconds,
        expected_track_length_seconds=TestPlay.expected_track_length_seconds,
        add_tracks_to_player_time=TestPlay.add_tracks_to_player_time,
        change_reason=TestPlay.change_reason,
        context=TestPlay.context,
        context_item=TestPlay.context_item,
        radio_session_id=TestPlay.radio_session_id,
        batch_id=TestPlay.batch_id,
        generative_stream_id=TestPlay.generative_stream_id,
        navigation_id=TestPlay.navigation_id,
        playback_action_id=TestPlay.playback_action_id,
        event_id=TestPlay.event_id,
        block_id=TestPlay.block_id,
        entity_id=TestPlay.entity_id,
        alice_session_id=TestPlay.alice_session_id,
        listen_activity=TestPlay.listen_activity,
        audio_output_type=TestPlay.audio_output_type,
        audio_output_name=TestPlay.audio_output_name,
        audio_auto=TestPlay.audio_auto,
        max_player_stage=TestPlay.max_player_stage,
        fade_mode=TestPlay.fade_mode,
        min_track_volume=TestPlay.min_track_volume,
        max_track_volume=TestPlay.max_track_volume,
        meta=TestPlay.meta,
        from_cache=TestPlay.from_cache,
        seek=TestPlay.seek,
        pause=TestPlay.pause,
        smart_preview=TestPlay.smart_preview,
        is_repeated=TestPlay.is_repeated,
        is_restored=TestPlay.is_restored,
        is_live_playable_index=TestPlay.is_live_playable_index,
        is_from_pumpkin=TestPlay.is_from_pumpkin,
        is_from_autoflow=TestPlay.is_from_autoflow,
        is_from_offline_wave=TestPlay.is_from_offline_wave,
        utm_campaign=TestPlay.utm_campaign,
        utm_medium=TestPlay.utm_medium,
        utm_source=TestPlay.utm_source,
        utm_term=TestPlay.utm_term,
        yclid=TestPlay.yclid,
    )


@pytest.fixture(scope='session')
def track_stream() -> TrackStream:
    return TrackStream(
        track_id=TestTrackStream.track_id,
        position_sec=TestTrackStream.position_sec,
        track_length_sec=TestTrackStream.track_length_sec,
        finished=TestTrackStream.finished,
        timestamp=TestTrackStream.timestamp,
    )


@pytest.fixture(scope='session')
def streams_progress(track_stream: TrackStream) -> StreamsProgress:
    return StreamsProgress(
        last_sync_timestamp=TestStreamsProgress.last_sync_timestamp,
        track_streams=[track_stream],
    )


@pytest.fixture(scope='session')
def file_info_batch(file_download_info: FileDownloadInfo) -> FileInfoBatch:
    return FileInfoBatch(
        download_infos=[file_download_info],
        file_infos=[file_download_info],
    )


@pytest.fixture(scope='session')
def track_availability() -> TrackAvailability:
    return TrackAvailability(
        track_id=TestTrackAvailability.track_id,
        available=TestTrackAvailability.available,
    )


@pytest.fixture(scope='session')
def tracks_availability(track_availability: TrackAvailability) -> TracksAvailability:
    return TracksAvailability(
        availabilities=[track_availability],
    )


@pytest.fixture(scope='session')
def lyric_view() -> LyricView:
    return LyricView(
        id=TestLyricView.id,
        track_id=TestLyricView.track_id,
        lyric_id=TestLyricView.lyric_id,
        external_lyric_id=TestLyricView.external_lyric_id,
        major_id=TestLyricView.major_id,
        lyric_format=TestLyricView.lyric_format,
        album_id=TestLyricView.album_id,
        playlist_id=TestLyricView.playlist_id,
        major_label_clicks=TestLyricView.major_label_clicks,
    )


@pytest.fixture(scope='session')
def lyric_views_status() -> LyricViewsStatus:
    return LyricViewsStatus(
        status=TestLyricViewsStatus.status,
    )


@pytest.fixture(scope='session')
def library_ids() -> LibraryIds:
    return LibraryIds(
        default_library=TestLibraryIds.default_library,
        library=TestLibraryIds.library,
        artists=TestLibraryIds.artists,
        albums=TestLibraryIds.albums,
        playlists=TestLibraryIds.playlists,
        users=TestLibraryIds.users,
        genres=TestLibraryIds.genres,
        labels=TestLibraryIds.labels,
    )


@pytest.fixture(scope='session')
def collection_sync_checksum() -> CollectionSyncChecksum:
    return CollectionSyncChecksum(
        album_ids_mur_mur2=TestCollectionSyncChecksum.album_ids_mur_mur2,
        liked_artist_ids_mur_mur2=TestCollectionSyncChecksum.liked_artist_ids_mur_mur2,
        disliked_artist_ids_mur_mur2=TestCollectionSyncChecksum.disliked_artist_ids_mur_mur2,
        liked_clip_ids_mur_mur2=TestCollectionSyncChecksum.liked_clip_ids_mur_mur2,
        disliked_clip_ids_mur_mur2=TestCollectionSyncChecksum.disliked_clip_ids_mur_mur2,
        liked_track_ids_mur_mur2=TestCollectionSyncChecksum.liked_track_ids_mur_mur2,
        disliked_track_ids_mur_mur2=TestCollectionSyncChecksum.disliked_track_ids_mur_mur2,
        liked_waves_mur_mur2=TestCollectionSyncChecksum.liked_waves_mur_mur2,
        track_ids_mur_mur2=TestCollectionSyncChecksum.track_ids_mur_mur2,
    )


@pytest.fixture(scope='session')
def collection_sync_info(collection_sync_checksum: CollectionSyncChecksum) -> CollectionSyncInfo:
    return CollectionSyncInfo(
        revision=TestCollectionSyncInfo.revision,
        snapshot=TestCollectionSyncInfo.snapshot,
        checksum=collection_sync_checksum,
    )


@pytest.fixture(scope='session')
def collection_sync_item() -> CollectionSyncItem:
    return CollectionSyncItem(
        track_id=TestCollectionSyncItem.track_id,
        album_id=TestCollectionSyncItem.album_id,
        artist_id=TestCollectionSyncItem.artist_id,
        clip_id=TestCollectionSyncItem.clip_id,
        seeds=TestCollectionSyncItem.seeds,
        timestamp=TestCollectionSyncItem.timestamp,
    )


@pytest.fixture(scope='session')
def collection_sync_error() -> CollectionSyncError:
    return CollectionSyncError(
        code=TestCollectionSyncError.code,
    )


@pytest.fixture(scope='session')
def collection_sync_values(collection_sync_item: CollectionSyncItem) -> CollectionSyncValues:
    return CollectionSyncValues(
        liked=[collection_sync_item],
        disliked=[collection_sync_item],
    )


@pytest.fixture(scope='session')
def collection_sync_section(
    collection_sync_info: CollectionSyncInfo,
    collection_sync_values: CollectionSyncValues,
    collection_sync_error: CollectionSyncError,
) -> CollectionSyncSection:
    return CollectionSyncSection(
        info=collection_sync_info,
        values=collection_sync_values,
        error=collection_sync_error,
    )


@pytest.fixture(scope='session')
def collection_sync_playlist_id() -> CollectionSyncPlaylistId:
    return CollectionSyncPlaylistId(
        uid=TestCollectionSyncPlaylistId.uid,
        kind=TestCollectionSyncPlaylistId.kind,
        timestamp=TestCollectionSyncPlaylistId.timestamp,
    )


@pytest.fixture(scope='session')
def collection_sync_playlist(
    collection_sync_playlist_id: CollectionSyncPlaylistId,
    collection_sync_info: CollectionSyncInfo,
    collection_sync_item: CollectionSyncItem,
) -> CollectionSyncPlaylist:
    return CollectionSyncPlaylist(
        composite_data=collection_sync_playlist_id,
        info=collection_sync_info,
        values=[collection_sync_item],
    )


@pytest.fixture(scope='session')
def collection_sync_playlists_values(collection_sync_playlist: CollectionSyncPlaylist) -> CollectionSyncPlaylistsValues:
    return CollectionSyncPlaylistsValues(
        liked=[collection_sync_playlist],
        playlists=[collection_sync_playlist],
    )


@pytest.fixture(scope='session')
def collection_sync_playlists(
    collection_sync_playlists_values: CollectionSyncPlaylistsValues, collection_sync_error: CollectionSyncError
) -> CollectionSyncPlaylists:
    return CollectionSyncPlaylists(
        values=collection_sync_playlists_values,
        error=collection_sync_error,
    )


@pytest.fixture(scope='session')
def collection_sync_presaves_values(upcoming_album: UpcomingAlbum) -> CollectionSyncPresavesValues:
    return CollectionSyncPresavesValues(
        presaved_albums=[upcoming_album],
    )


@pytest.fixture(scope='session')
def collection_sync_presaves(
    collection_sync_presaves_values: CollectionSyncPresavesValues, collection_sync_error: CollectionSyncError
) -> CollectionSyncPresaves:
    return CollectionSyncPresaves(
        values=collection_sync_presaves_values,
        error=collection_sync_error,
    )


@pytest.fixture(scope='session')
def collection_sync_sections(
    collection_sync_section: CollectionSyncSection,
    collection_sync_playlists: CollectionSyncPlaylists,
    collection_sync_presaves: CollectionSyncPresaves,
) -> CollectionSyncSections:
    return CollectionSyncSections(
        liked_tracks=collection_sync_section,
        liked_albums=collection_sync_section,
        liked_artists=collection_sync_section,
        liked_clips=collection_sync_section,
        liked_waves=collection_sync_section,
        liked_playlists=collection_sync_playlists,
        own_playlists=collection_sync_playlists,
        presaved_albums=collection_sync_presaves,
    )


@pytest.fixture(scope='session')
def collection_sync(collection_sync_sections: CollectionSyncSections) -> CollectionSync:
    return CollectionSync(
        values=collection_sync_sections,
    )


@pytest.fixture(scope='session')
def liked_albums_page(like_album: Like, pager: Pager) -> LikedAlbumsPage:
    return LikedAlbumsPage(
        albums=[like_album],
        pager=pager,
    )


@pytest.fixture(scope='session')
def liked_artists_page(like_artist: Like, pager: Pager) -> LikedArtistsPage:
    return LikedArtistsPage(
        artists=[like_artist],
        pager=pager,
    )


@pytest.fixture(scope='session')
def search_filter() -> SearchFilter:
    return SearchFilter(
        id=TestSearchFilter.id,
        display_name=TestSearchFilter.display_name,
    )


@pytest.fixture(scope='session')
def search_wave(id_: Id, wave_agent: WaveAgent) -> SearchWave:
    return SearchWave(
        id=id_,
        seeds=TestSearchWave.seeds,
        title=TestSearchWave.title,
        sub_title=TestSearchWave.sub_title,
        color=TestSearchWave.color,
        image=TestSearchWave.image,
        agent=wave_agent,
    )


@pytest.fixture(scope='session')
def search_best_album(album: Album, artist: Artist, album_trailer_status: AlbumTrailerStatus) -> SearchBestAlbum:
    return SearchBestAlbum(
        album=album,
        artists=[artist],
        trailer=album_trailer_status,
        likes_count=TestSearchBestAlbum.likes_count,
        release_date=TestSearchBestAlbum.release_date,
        release_year=TestSearchBestAlbum.release_year,
    )


@pytest.fixture(scope='session')
def search_best_playlist(playlist: Playlist, playlist_availability: PlaylistAvailability) -> SearchBestPlaylist:
    return SearchBestPlaylist(
        playlist=playlist,
        generated_playlist_type=TestSearchBestPlaylist.generated_playlist_type,
        likes_count=TestSearchBestPlaylist.likes_count,
        track_count=TestSearchBestPlaylist.track_count,
        trailer=playlist_availability,
        child_content=TestSearchBestPlaylist.child_content,
    )


@pytest.fixture(scope='session')
def search_best_wave(wave_colors: WaveColors, wave_agent: WaveAgent) -> SearchBestWave:
    return SearchBestWave(
        title=TestSearchBestWave.title,
        header=TestSearchBestWave.header,
        station_id=TestSearchBestWave.station_id,
        seeds=TestSearchBestWave.seeds,
        animation_url=TestSearchBestWave.animation_url,
        background_image_url=TestSearchBestWave.background_image_url,
        image_url=TestSearchBestWave.image_url,
        compact_image_url=TestSearchBestWave.compact_image_url,
        colors=wave_colors,
        agent=wave_agent,
    )


@pytest.fixture(scope='session')
def search_best_overview() -> SearchBestOverview:
    return SearchBestOverview(
        title=TestSearchBestOverview.title,
        message=TestSearchBestOverview.message,
        expandable=TestSearchBestOverview.expandable,
        visible_lines=TestSearchBestOverview.visible_lines,
    )


@pytest.fixture(scope='session')
def search_best_releases(search_best_album: SearchBestAlbum, track: Track) -> SearchBestReleases:
    return SearchBestReleases(
        releases=[search_best_album],
        has_recent_releases=TestSearchBestReleases.has_recent_releases,
        top_tracks=[track],
    )


@pytest.fixture(scope='session')
def search_best_artists(artist: Artist) -> SearchBestArtists:
    return SearchBestArtists(
        title=TestSearchBestArtists.title,
        artists=[artist],
    )


@pytest.fixture(scope='session')
def search_mixed_item(
    track: Track,
    album: Album,
    artist: Artist,
    playlist: Playlist,
    clip: Clip,
    concert_feed_item_data: ConcertFeedItemData,
    search_wave: SearchWave,
    similar_entity_data: SimilarEntityData,
    search_best_album: SearchBestAlbum,
    artist_info: ArtistInfo,
    search_best_artists: SearchBestArtists,
    search_best_playlist: SearchBestPlaylist,
    concert: Concert,
    upcoming_album: UpcomingAlbum,
    search_best_releases: SearchBestReleases,
    search_best_overview: SearchBestOverview,
    search_best_wave: SearchBestWave,
) -> SearchMixedItem:
    return SearchMixedItem(
        type=TestSearchMixedItem.type,
        track=track,
        album=album,
        artist=artist,
        playlist=playlist,
        clip=clip,
        podcast=album,
        podcast_episode=track,
        concert=concert_feed_item_data,
        wave=search_wave,
        q2v_wave=similar_entity_data,
        best_result_track=track,
        best_result_album=search_best_album,
        best_result_recent_release=search_best_album,
        best_result_artist=artist_info,
        best_result_artists_related=search_best_artists,
        best_result_playlist=search_best_playlist,
        best_result_clip=clip,
        best_result_concert=concert,
        best_result_upcoming=upcoming_album,
        best_result_releases=search_best_releases,
        best_result_overview=search_best_overview,
        best_result_wave=search_best_wave,
        best_result_podcast=search_best_album,
        best_result_podcast_episode=track,
        best_result_book_chapter=track,
        best_result_non_music=search_best_album,
    )


@pytest.fixture(scope='session')
def search_mixed(search_mixed_item: SearchMixedItem, search_filter: SearchFilter) -> SearchMixed:
    return SearchMixed(
        search_request_id=TestSearchMixed.search_request_id,
        text=TestSearchMixed.text,
        results=[search_mixed_item],
        best_results=[search_mixed_item],
        q2v_results=[search_mixed_item],
        filters=[search_filter],
        last_page=TestSearchMixed.last_page,
        per_page=TestSearchMixed.per_page,
        misspell_corrected=TestSearchMixed.misspell_corrected,
        misspell_result=TestSearchMixed.misspell_result,
        misspell_original=TestSearchMixed.misspell_original,
        response_type=TestSearchMixed.response_type,
    )


@pytest.fixture(scope='session')
def search_feedback() -> SearchFeedback:
    return SearchFeedback(
        search_request_id=TestSearchFeedback.search_request_id,
        query=TestSearchFeedback.query,
        entity_id=TestSearchFeedback.entity_id,
        click_type=TestSearchFeedback.click_type,
        timestamp=TestSearchFeedback.timestamp,
        client_now=TestSearchFeedback.client_now,
        page=TestSearchFeedback.page,
        position=TestSearchFeedback.position,
        absolute_position=TestSearchFeedback.absolute_position,
        block_type=TestSearchFeedback.block_type,
        block_position=TestSearchFeedback.block_position,
        absolute_block_position=TestSearchFeedback.absolute_block_position,
        client_search_context=TestSearchFeedback.client_search_context,
        search_type=TestSearchFeedback.search_type,
        corrected_query=TestSearchFeedback.corrected_query,
    )


@pytest.fixture(scope='session')
def ugc_upload() -> UgcUpload:
    return UgcUpload(
        post_target=TestUgcUpload.post_target,
        poll_result=TestUgcUpload.poll_result,
        ugc_track_id=TestUgcUpload.ugc_track_id,
    )


@pytest.fixture(scope='session')
def chart_position() -> ChartPosition:
    return ChartPosition(
        position=TestChartPosition.position,
        progress=TestChartPosition.progress,
        shift=TestChartPosition.shift,
    )


@pytest.fixture(scope='session')
def album_chart_item(album: Album, chart_position: ChartPosition) -> AlbumChartItem:
    return AlbumChartItem(
        album=album,
        chart_position=chart_position,
        block_entity_data_id=TestAlbumChartItem.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def album_chart(album_chart_item: AlbumChartItem) -> AlbumChart:
    return AlbumChart(
        chart_type=TestAlbumChart.chart_type,
        type_for_from=TestAlbumChart.type_for_from,
        title=TestAlbumChart.title,
        description=TestAlbumChart.description,
        chart_positions=[album_chart_item],
        background_image_url=TestAlbumChart.background_image_url,
        background_video_url=TestAlbumChart.background_video_url,
        background_video_id=TestAlbumChart.background_video_id,
    )


@pytest.fixture(scope='session')
def catalogue_menu_item() -> CatalogueMenuItem:
    return CatalogueMenuItem(
        title=TestCatalogueMenuItem.title,
        covers=TestCatalogueMenuItem.covers,
        block_entity_data_id=TestCatalogueMenuItem.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def catalogue_banner() -> CatalogueBanner:
    return CatalogueBanner(
        text=TestCatalogueBanner.text,
        button_text=TestCatalogueBanner.button_text,
        url=TestCatalogueBanner.url,
        url_scheme=TestCatalogueBanner.url_scheme,
        block_entity_data_id=TestCatalogueBanner.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def catalogue_category() -> CatalogueCategory:
    return CatalogueCategory(
        category_id=TestCatalogueCategory.category_id,
        title=TestCatalogueCategory.title,
        url=TestCatalogueCategory.url,
        url_scheme=TestCatalogueCategory.url_scheme,
        text_color=TestCatalogueCategory.text_color,
        text_background_color=TestCatalogueCategory.text_background_color,
        background_image_uri=TestCatalogueCategory.background_image_uri,
        has_background_image_text=TestCatalogueCategory.has_background_image_text,
        voice_title=TestCatalogueCategory.voice_title,
        block_entity_data_id=TestCatalogueCategory.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def catalogue_promotion() -> CataloguePromotion:
    return CataloguePromotion(
        promo_id=TestCataloguePromotion.promo_id,
        title=TestCataloguePromotion.title,
        subtitle=TestCataloguePromotion.subtitle,
        heading=TestCataloguePromotion.heading,
        url=TestCataloguePromotion.url,
        url_scheme=TestCataloguePromotion.url_scheme,
        image=TestCataloguePromotion.image,
        block_entity_data_id=TestCataloguePromotion.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def catalogue_menu_tab() -> CatalogueMenuTab:
    return CatalogueMenuTab(
        id=TestCatalogueMenuTab.id,
        title=TestCatalogueMenuTab.title,
        type=TestCatalogueMenuTab.type,
        url=TestCatalogueMenuTab.url,
        url_scheme=TestCatalogueMenuTab.url_scheme,
        block_entity_data_id=TestCatalogueMenuTab.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def catalogue_widget() -> CatalogueWidget:
    return CatalogueWidget(
        type=TestCatalogueWidget.type,
        title=TestCatalogueWidget.title,
        subtitle=TestCatalogueWidget.subtitle,
        text=TestCatalogueWidget.text,
        image_path=TestCatalogueWidget.image_path,
        block_entity_data_id=TestCatalogueWidget.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def catalogue_block(catalogue_block_entity: CatalogueBlockEntity) -> CatalogueBlock:
    return CatalogueBlock(
        id=TestCatalogueBlock.id,
        title=TestCatalogueBlock.title,
        description=TestCatalogueBlock.description,
        type=TestCatalogueBlock.type,
        type_for_from=TestCatalogueBlock.type_for_from,
        view_all_url=TestCatalogueBlock.view_all_url,
        view_all_url_scheme=TestCatalogueBlock.view_all_url_scheme,
        entities=[catalogue_block_entity],
    )


@pytest.fixture(scope='session')
def catalogue(catalogue_block: CatalogueBlock) -> Catalogue:
    return Catalogue(
        title=TestCatalogue.title,
        blocks=[catalogue_block],
        rup_enabled=TestCatalogue.rup_enabled,
    )


@pytest.fixture(scope='session')
def category_albums() -> CategoryAlbums:
    return CategoryAlbums(
        title=TestCategoryAlbums.title,
        type_for_from=TestCategoryAlbums.type_for_from,
        albums=TestCategoryAlbums.albums,
    )


@pytest.fixture(scope='session')
def editorial_albums() -> EditorialAlbums:
    return EditorialAlbums(
        title=TestEditorialAlbums.title,
        type_for_from=TestEditorialAlbums.type_for_from,
        entities=TestEditorialAlbums.entities,
    )


@pytest.fixture(scope='session')
def editorial_playlists(playlist_id: PlaylistId) -> EditorialPlaylists:
    return EditorialPlaylists(
        title=TestEditorialPlaylists.title,
        type_for_from=TestEditorialPlaylists.type_for_from,
        entities=[playlist_id],
    )


@pytest.fixture(scope='session')
def bookshelf_entity(album: Album, track: Track) -> BookshelfEntity:
    return BookshelfEntity(
        type=TestBookshelfEntity.type,
        album=album,
        track=track,
        listening_date=TestBookshelfEntity.listening_date,
    )


@pytest.fixture(scope='session')
def bookshelf(bookshelf_entity: BookshelfEntity, pager: Pager) -> Bookshelf:
    return Bookshelf(
        title=TestBookshelf.title,
        type_for_from=TestBookshelf.type_for_from,
        entities=[bookshelf_entity],
        pager=pager,
    )


@pytest.fixture(scope='session')
def new_episodes_entity(playlist: Playlist, track: Track) -> NewEpisodesEntity:
    return NewEpisodesEntity(
        type=TestNewEpisodesEntity.type,
        playlist=playlist,
        track=track,
    )


@pytest.fixture(scope='session')
def new_episodes_block(new_episodes_entity: NewEpisodesEntity) -> NewEpisodesBlock:
    return NewEpisodesBlock(
        id=TestNewEpisodesBlock.id,
        title=TestNewEpisodesBlock.title,
        type=TestNewEpisodesBlock.type,
        type_for_from=TestNewEpisodesBlock.type_for_from,
        entities=[new_episodes_entity],
    )


@pytest.fixture(scope='session')
def new_episodes(new_episodes_block: NewEpisodesBlock) -> NewEpisodes:
    return NewEpisodes(
        title=TestNewEpisodes.title,
        blocks=[new_episodes_block],
    )


@pytest.fixture(scope='session')
def playlist_personal_data(cover: Cover) -> PlaylistPersonalData:
    return PlaylistPersonalData(
        ever_played=TestPlaylistPersonalData.ever_played,
        cover_without_text=cover,
        url_part=TestPlaylistPersonalData.url_part,
    )


@pytest.fixture(scope='session')
def skeleton_show_condition() -> SkeletonShowCondition:
    return SkeletonShowCondition(
        condition=TestSkeletonShowCondition.condition,
        meta=TestSkeletonShowCondition.meta,
    )


@pytest.fixture(scope='session')
def skeleton(skeleton_block: SkeletonBlock) -> Skeleton:
    return Skeleton(
        id=TestSkeleton.id,
        title=TestSkeleton.title,
        blocks=[skeleton_block],
    )


@pytest.fixture(scope='session')
def landing_item_data(
    album: Album,
    album_trailer_status: AlbumTrailerStatus,
    artist: Artist,
    chart_position: ChartPosition,
    cover: Cover,
    playlist: Playlist,
    skeleton_view_all_action: SkeletonViewAllAction,
    track: Track,
    clip: Clip,
    wave: Wave,
    wave_agent: WaveAgent,
    wave_room: WaveRoom,
    landing_item_style: LandingItemStyle,
) -> LandingItemData:
    return LandingItemData(
        id=TestLandingItemData.id,
        title=TestLandingItemData.title,
        description=TestLandingItemData.description,
        playlist_type=TestLandingItemData.playlist_type,
        album=album,
        artists=[artist],
        artist=artist,
        playlist=playlist,
        track=track,
        chart=chart_position,
        likes_count=TestLandingItemData.likes_count,
        track_count=TestLandingItemData.track_count,
        bookmate_option_required=TestLandingItemData.bookmate_option_required,
        trailer=album_trailer_status,
        action=skeleton_view_all_action,
        covers=[cover],
        clip=clip,
        wave=wave,
        agent=wave_agent,
        room=wave_room,
        cover=cover,
        style=landing_item_style,
        view_all_action=skeleton_view_all_action,
        notify=TestLandingItemData.notify,
        id_for_from=TestLandingItemData.id_for_from,
        generated_playlist_type=TestLandingItemData.generated_playlist_type,
        release_date=TestLandingItemData.release_date,
        presave_date=TestLandingItemData.presave_date,
        milliseconds_until_release=TestLandingItemData.milliseconds_until_release,
    )


@pytest.fixture(scope='session')
def landing_item(landing_item_data: LandingItemData, landing_item_style: LandingItemStyle) -> LandingItem:
    return LandingItem(
        type=TestLandingItem.type,
        data=landing_item_data,
        style=landing_item_style,
        title=TestLandingItem.title,
        station_id=TestLandingItem.station_id,
        image_url=TestLandingItem.image_url,
        like_timestamp=TestLandingItem.like_timestamp,
    )


@pytest.fixture(scope='session')
def landing_items_web_meta() -> LandingItemsWebMeta:
    return LandingItemsWebMeta(
        title=TestLandingItemsWebMeta.title,
        description=TestLandingItemsWebMeta.description,
    )


@pytest.fixture(scope='session')
def landing_items_web(landing_items_web_meta: LandingItemsWebMeta) -> LandingItemsWeb:
    return LandingItemsWeb(
        meta=landing_items_web_meta,
    )


@pytest.fixture(scope='session')
def landing_items(landing_item: LandingItem, landing_items_web: LandingItemsWeb, pager: Pager) -> LandingItems:
    return LandingItems(
        title=TestLandingItems.title,
        items=[landing_item],
        pager=pager,
        web=landing_items_web,
    )


@pytest.fixture(scope='session')
def special_header_theme() -> SpecialHeaderTheme:
    return SpecialHeaderTheme(
        bg_image_url=TestSpecialHeaderTheme.bg_image_url,
        animation_url=TestSpecialHeaderTheme.animation_url,
        button_color=TestSpecialHeaderTheme.button_color,
        button_title_color=TestSpecialHeaderTheme.button_title_color,
        text_color=TestSpecialHeaderTheme.text_color,
        title_color=TestSpecialHeaderTheme.title_color,
        doodle_image_url=TestSpecialHeaderTheme.doodle_image_url,
    )


@pytest.fixture(scope='session')
def special_header_button(skeleton_view_all_action: SkeletonViewAllAction) -> SpecialHeaderButton:
    return SpecialHeaderButton(
        title=TestSpecialHeaderButton.title,
        action=skeleton_view_all_action,
    )


@pytest.fixture(scope='session')
def special_header_doodle(skeleton_view_all_action: SkeletonViewAllAction) -> SpecialHeaderDoodle:
    return SpecialHeaderDoodle(
        action=skeleton_view_all_action,
    )


@pytest.fixture(scope='session')
def special_header(
    special_header_button: SpecialHeaderButton,
    special_header_doodle: SpecialHeaderDoodle,
    special_header_theme: SpecialHeaderTheme,
) -> SpecialHeader:
    return SpecialHeader(
        title=TestSpecialHeader.title,
        light_theme=special_header_theme,
        dark_theme=special_header_theme,
        button=special_header_button,
        doodle=special_header_doodle,
    )


@pytest.fixture(scope='session')
def infinite_feed_entity(playlist: Playlist) -> InfiniteFeedEntity:
    return InfiniteFeedEntity(
        type=TestInfiniteFeedEntity.type,
        auto_playlist_type=TestInfiniteFeedEntity.auto_playlist_type,
        data=playlist,
    )


@pytest.fixture(scope='session')
def infinite_feed_row(infinite_feed_entity: InfiniteFeedEntity) -> InfiniteFeedRow:
    return InfiniteFeedRow(
        row_id=TestInfiniteFeedRow.row_id,
        type=TestInfiniteFeedRow.type,
        type_for_from=TestInfiniteFeedRow.type_for_from,
        title=TestInfiniteFeedRow.title,
        entities=[infinite_feed_entity],
    )


@pytest.fixture(scope='session')
def infinite_feed(infinite_feed_row: InfiniteFeedRow) -> InfiniteFeed:
    return InfiniteFeed(
        batch_number=TestInfiniteFeed.batch_number,
        has_next_batch=TestInfiniteFeed.has_next_batch,
        rows=[infinite_feed_row],
        pumpkin=TestInfiniteFeed.pumpkin,
    )


@pytest.fixture(scope='session')
def top_by_genre(album: Album, metatag_artist_entry: MetatagArtistEntry, pager: Pager, track: Track) -> TopByGenre:
    return TopByGenre(
        genre=TestTopByGenre.genre,
        pager=pager,
        albums=[album],
        artists=[metatag_artist_entry],
        tracks=[track],
    )


@pytest.fixture(scope='session')
def track_filter() -> TrackFilter:
    return TrackFilter(
        id=TestTrackFilter.id,
        name=TestTrackFilter.name,
        tracks=TestTrackFilter.tracks,
    )


@pytest.fixture(scope='session')
def track_filters(track_filter: TrackFilter) -> TrackFilters:
    return TrackFilters(
        filters=[track_filter],
    )


@pytest.fixture(scope='session')
def feed_promotion_playlist(playlist: Playlist) -> FeedPromotionPlaylist:
    return FeedPromotionPlaylist(
        playlist=playlist,
    )


@pytest.fixture(scope='session')
def feed_promotion(
    album: Album, artist: Artist, feed_promotion_playlist: FeedPromotionPlaylist, pager: Pager
) -> FeedPromotion:
    return FeedPromotion(
        promo_id=TestFeedPromotion.promo_id,
        title=TestFeedPromotion.title,
        subtitle=TestFeedPromotion.subtitle,
        heading=TestFeedPromotion.heading,
        category=TestFeedPromotion.category,
        title_url=TestFeedPromotion.title_url,
        subtitle_url=TestFeedPromotion.subtitle_url,
        description=TestFeedPromotion.description,
        background=TestFeedPromotion.background,
        image_position=TestFeedPromotion.image_position,
        promotion_type=TestFeedPromotion.promotion_type,
        start_date=TestFeedPromotion.start_date,
        tags=TestFeedPromotion.tags,
        pager=pager,
        artists=[artist],
        albums=[album],
        playlists=[feed_promotion_playlist],
    )


@pytest.fixture(scope='session')
def feed_wizard_genres(wizard_genre: WizardGenre) -> FeedWizardGenres:
    return FeedWizardGenres(
        genres=[wizard_genre],
    )


@pytest.fixture(scope='session')
def feed_wizard_artists(artist: Artist) -> FeedWizardArtists:
    return FeedWizardArtists(
        artists=[artist],
        liked_artists=TestFeedWizardArtists.liked_artists,
    )


@pytest.fixture(scope='session')
def personal_top_artist(artist: Artist, chart_position: ChartPosition) -> PersonalTopArtist:
    return PersonalTopArtist(
        artist=artist,
        listen_time_seconds=TestPersonalTopArtist.listen_time_seconds,
        top=chart_position,
    )


@pytest.fixture(scope='session')
def personal_top_artists(personal_top_artist: PersonalTopArtist) -> PersonalTopArtists:
    return PersonalTopArtists(
        artists=[personal_top_artist],
    )


@pytest.fixture(scope='session')
def wheel_resume_from() -> WheelResumeFrom:
    return WheelResumeFrom(
        track_id=TestWheelResumeFrom.track_id,
        start_position_sec=TestWheelResumeFrom.start_position_sec,
    )


@pytest.fixture(scope='session')
def wheel_item_data(
    album: Album,
    artist: Artist,
    cover: Cover,
    skeleton_view_all_action: SkeletonViewAllAction,
    wave: Wave,
    wave_agent: WaveAgent,
    wheel_resume_from: WheelResumeFrom,
) -> WheelItemData:
    return WheelItemData(
        id=TestWheelItemData.id,
        title=TestWheelItemData.title,
        description=TestWheelItemData.description,
        wave=wave,
        agent=wave_agent,
        album=album,
        artists=[artist],
        resume_from=wheel_resume_from,
        action=skeleton_view_all_action,
        cover=cover,
        color=TestWheelItemData.color,
    )


@pytest.fixture(scope='session')
def wheel_item(wheel_item_data: WheelItemData) -> WheelItem:
    return WheelItem(
        id=TestWheelItem.id,
        type=TestWheelItem.type,
        style=TestWheelItem.style,
        description=TestWheelItem.description,
        data=wheel_item_data,
    )


@pytest.fixture(scope='session')
def wheel(wheel_item: WheelItem) -> Wheel:
    return Wheel(
        wheel_id=TestWheel.wheel_id,
        items=[wheel_item],
    )


@pytest.fixture(scope='session')
def wheel_context_data() -> WheelContextData:
    return WheelContextData(
        id=TestWheelContextData.id,
        playlist_uuid=TestWheelContextData.playlist_uuid,
        seeds=TestWheelContextData.seeds,
    )


@pytest.fixture(scope='session')
def wheel_context(wheel_context_data: WheelContextData) -> WheelContext:
    return WheelContext(
        type=TestWheelContext.type,
        data=wheel_context_data,
    )


@pytest.fixture(scope='session')
def wheel_feedback_item() -> WheelFeedbackItem:
    return WheelFeedbackItem(
        type=TestWheelFeedbackItem.type,
        id=TestWheelFeedbackItem.id,
    )


@pytest.fixture(scope='session')
def wheel_feedback(wheel_feedback_item: WheelFeedbackItem) -> WheelFeedback:
    return WheelFeedback(
        wheel_id=TestWheelFeedback.wheel_id,
        timestamp=TestWheelFeedback.timestamp,
        event_type=TestWheelFeedback.event_type,
        item=wheel_feedback_item,
        position=TestWheelFeedback.position,
    )


@pytest.fixture(scope='session')
def recap_logos() -> RecapLogos:
    return RecapLogos(
        card=TestRecapLogos.card,
        portrait=TestRecapLogos.portrait,
        landscape=TestRecapLogos.landscape,
    )


@pytest.fixture(scope='session')
def recap_background() -> RecapBackground:
    return RecapBackground(
        bg_image_url=TestRecapBackground.bg_image_url,
        video_url=TestRecapBackground.video_url,
        video_id=TestRecapBackground.video_id,
        first_frame_thumb_hash=TestRecapBackground.first_frame_thumb_hash,
        first_frame_video_url=TestRecapBackground.first_frame_video_url,
        last_frame_video_url=TestRecapBackground.last_frame_video_url,
        with_sound=TestRecapBackground.with_sound,
        with_personal_color=TestRecapBackground.with_personal_color,
        video_loop_enabled=TestRecapBackground.video_loop_enabled,
    )


@pytest.fixture(scope='session')
def recap_meta() -> RecapMeta:
    return RecapMeta(
        color=TestRecapMeta.color,
        animation_delay=TestRecapMeta.animation_delay,
    )


@pytest.fixture(scope='session')
def recap_button_data(skeleton_view_all_action: SkeletonViewAllAction) -> RecapButtonData:
    return RecapButtonData(
        title=TestRecapButtonData.title,
        message=TestRecapButtonData.message,
        action=skeleton_view_all_action,
        bg_color=TestRecapButtonData.bg_color,
        title_color=TestRecapButtonData.title_color,
        button_color=TestRecapButtonData.button_color,
        text_color=TestRecapButtonData.text_color,
        image_url=TestRecapButtonData.image_url,
    )


@pytest.fixture(scope='session')
def recap_button(recap_button_data: RecapButtonData) -> RecapButton:
    return RecapButton(
        type=TestRecapButton.type,
        data=recap_button_data,
    )


@pytest.fixture(scope='session')
def recap_disclaimer() -> RecapDisclaimer:
    return RecapDisclaimer(
        text=TestRecapDisclaimer.text,
        text_color=TestRecapDisclaimer.text_color,
    )


@pytest.fixture(scope='session')
def recap_margin() -> RecapMargin:
    return RecapMargin(
        left=TestRecapMargin.left,
        right=TestRecapMargin.right,
        top=TestRecapMargin.top,
        bottom=TestRecapMargin.bottom,
    )


@pytest.fixture(scope='session')
def recap_font_size() -> RecapFontSize:
    return RecapFontSize(
        type=TestRecapFontSize.type,
        value=TestRecapFontSize.value,
        min=TestRecapFontSize.min,
        max=TestRecapFontSize.max,
    )


@pytest.fixture(scope='session')
def recap_text_style(recap_font_size: RecapFontSize) -> RecapTextStyle:
    return RecapTextStyle(
        font=TestRecapTextStyle.font,
        font_size=recap_font_size,
        line_height_multiplier=TestRecapTextStyle.line_height_multiplier,
        text_align=TestRecapTextStyle.text_align,
        color=TestRecapTextStyle.color,
    )


@pytest.fixture(scope='session')
def recap_size() -> RecapSize:
    return RecapSize(
        type=TestRecapSize.type,
        width=TestRecapSize.width,
        height=TestRecapSize.height,
    )


@pytest.fixture(scope='session')
def recap_image() -> RecapImage:
    return RecapImage(
        type=TestRecapImage.type,
        cover=TestRecapImage.cover,
        cover_mask=TestRecapImage.cover_mask,
        cover_background=TestRecapImage.cover_background,
        shape=TestRecapImage.shape,
    )


@pytest.fixture(scope='session')
def recap_block(
    recap_image: RecapImage, recap_margin: RecapMargin, recap_size: RecapSize, recap_text_style: RecapTextStyle
) -> RecapBlock:
    return RecapBlock(
        type=TestRecapBlock.type,
        text=TestRecapBlock.text,
        max_lines=TestRecapBlock.max_lines,
        text_style=recap_text_style,
        value=TestRecapBlock.value,
        image=recap_image,
        images=[recap_image],
        size=recap_size,
        scale_type=TestRecapBlock.scale_type,
        horizontal_alignment=TestRecapBlock.horizontal_alignment,
        margin=recap_margin,
    )


@pytest.fixture(scope='session')
def recap_layout() -> RecapLayout:
    return RecapLayout(
        type=TestRecapLayout.type,
    )


@pytest.fixture(scope='session')
def recap_stats_item(recap_image: RecapImage) -> RecapStatsItem:
    return RecapStatsItem(
        title=TestRecapStatsItem.title,
        subtitle=TestRecapStatsItem.subtitle,
        image=recap_image,
    )


@pytest.fixture(scope='session')
def recap_text() -> RecapText:
    return RecapText(
        title=TestRecapText.title,
        subtitle=TestRecapText.subtitle,
        size=TestRecapText.size,
    )


@pytest.fixture(scope='session')
def recap_rectangle() -> RecapRectangle:
    return RecapRectangle(
        x=TestRecapRectangle.x,
        y=TestRecapRectangle.y,
        z=TestRecapRectangle.z,
        width=TestRecapRectangle.width,
        height=TestRecapRectangle.height,
    )


@pytest.fixture(scope='session')
def recap_collage_image(recap_image: RecapImage, recap_rectangle: RecapRectangle) -> RecapCollageImage:
    return RecapCollageImage(
        rectangle=recap_rectangle,
        image=recap_image,
    )


@pytest.fixture(scope='session')
def recap_content_data(
    recap_block: RecapBlock,
    recap_collage_image: RecapCollageImage,
    recap_image: RecapImage,
    recap_layout: RecapLayout,
    recap_stats_item: RecapStatsItem,
    recap_text: RecapText,
) -> RecapContentData:
    return RecapContentData(
        vertical_alignment=TestRecapContentData.vertical_alignment,
        blocks=[recap_block],
        title=TestRecapContentData.title,
        subtitle=TestRecapContentData.subtitle,
        image=recap_image,
        overlay_image=TestRecapContentData.overlay_image,
        header=TestRecapContentData.header,
        layout=recap_layout,
        show_order=TestRecapContentData.show_order,
        items=[recap_stats_item],
        texts=[recap_text],
        images=[recap_collage_image],
    )


@pytest.fixture(scope='session')
def recap_content(recap_content_data: RecapContentData, recap_disclaimer: RecapDisclaimer) -> RecapContent:
    return RecapContent(
        type=TestRecapContent.type,
        data=recap_content_data,
        disclaimer=recap_disclaimer,
    )


@pytest.fixture(scope='session')
def recap_animation() -> RecapAnimation:
    return RecapAnimation(
        type=TestRecapAnimation.type,
        delay_ms=TestRecapAnimation.delay_ms,
        duration_ms=TestRecapAnimation.duration_ms,
    )


@pytest.fixture(scope='session')
def recap_video() -> RecapVideo:
    return RecapVideo(
        type=TestRecapVideo.type,
        from_ms=TestRecapVideo.from_ms,
        to_ms=TestRecapVideo.to_ms,
        position_ms=TestRecapVideo.position_ms,
        start_image_url=TestRecapVideo.start_image_url,
        end_image_url=TestRecapVideo.end_image_url,
    )


@pytest.fixture(scope='session')
def recap_user_action() -> RecapUserAction:
    return RecapUserAction(
        type=TestRecapUserAction.type,
    )


@pytest.fixture(scope='session')
def recap_user_actions(recap_user_action: RecapUserAction) -> RecapUserActions:
    return RecapUserActions(
        forward=recap_user_action,
        backward=recap_user_action,
    )


@pytest.fixture(scope='session')
def recap_backward_entry(recap_animation: RecapAnimation, recap_video: RecapVideo) -> RecapBackwardEntry:
    return RecapBackwardEntry(
        type=TestRecapBackwardEntry.type,
        animation=recap_animation,
        video=recap_video,
    )


@pytest.fixture(scope='session')
def recap_state(
    recap_animation: RecapAnimation,
    recap_background: RecapBackground,
    recap_backward_entry: RecapBackwardEntry,
    recap_user_actions: RecapUserActions,
    recap_video: RecapVideo,
) -> RecapState:
    return RecapState(
        id=TestRecapState.id,
        type=TestRecapState.type,
        advance=TestRecapState.advance,
        progress_percent=TestRecapState.progress_percent,
        button_hidden=TestRecapState.button_hidden,
        animation=recap_animation,
        video=recap_video,
        background=recap_background,
        backward_entry=recap_backward_entry,
        user_actions_during_transition=recap_user_actions,
    )


@pytest.fixture(scope='session')
def recap_slide(
    recap_background: RecapBackground,
    recap_button: RecapButton,
    recap_content: RecapContent,
    recap_meta: RecapMeta,
    recap_state: RecapState,
    trailer_info: TrailerInfo,
) -> RecapSlide:
    return RecapSlide(
        id=TestRecapSlide.id,
        background=recap_background,
        promo_logo=TestRecapSlide.promo_logo,
        button=recap_button,
        content=recap_content,
        trailer=trailer_info,
        stop_trailer_on_enter=TestRecapSlide.stop_trailer_on_enter,
        meta=recap_meta,
        states=[recap_state],
    )


@pytest.fixture(scope='session')
def recap_slides(recap_logos: RecapLogos, recap_slide: RecapSlide) -> RecapSlides:
    return RecapSlides(
        logo=TestRecapSlides.logo,
        logos=recap_logos,
        is_stories=TestRecapSlides.is_stories,
        slides=[recap_slide],
    )


@pytest.fixture(scope='session')
def promo_album() -> PromoAlbum:
    return PromoAlbum(
        active=TestPromoAlbum.active,
    )


@pytest.fixture(scope='session')
def words_card_action() -> WordsCardAction:
    return WordsCardAction(
        title=TestWordsCardAction.title,
        link=TestWordsCardAction.link,
        weblink=TestWordsCardAction.weblink,
        deeplink=TestWordsCardAction.deeplink,
        view_browser=TestWordsCardAction.view_browser,
    )


@pytest.fixture(scope='session')
def words_card_source(words_action_payload: WordsActionPayload) -> WordsCardSource:
    return WordsCardSource(
        title=TestWordsCardSource.title,
        url=TestWordsCardSource.url,
        favicon_url=TestWordsCardSource.favicon_url,
        view_browser=TestWordsCardSource.view_browser,
        payload=words_action_payload,
    )


@pytest.fixture(scope='session')
def words_analytic_payload() -> WordsAnalyticPayload:
    return WordsAnalyticPayload(
        object_type=TestWordsAnalyticPayload.object_type,
        object_id=TestWordsAnalyticPayload.object_id,
    )


@pytest.fixture(scope='session')
def words_card(
    words_analytic_payload: WordsAnalyticPayload, words_card_action: WordsCardAction, words_card_source: WordsCardSource
) -> WordsCard:
    return WordsCard(
        id=TestWordsCard.id,
        text=TestWordsCard.text,
        tags=TestWordsCard.tags,
        action=words_card_action,
        actions=[words_card_source],
        sources=[words_card_source],
        big_card_ids=TestWordsCard.big_card_ids,
        analytic_payload=words_analytic_payload,
    )


@pytest.fixture(scope='session')
def words_card_entry(words_card: WordsCard) -> WordsCardEntry:
    return WordsCardEntry(
        card=words_card,
        feedback_state=TestWordsCardEntry.feedback_state,
    )


@pytest.fixture(scope='session')
def track_words_cards(words_card_entry: WordsCardEntry) -> TrackWordsCards:
    return TrackWordsCards(
        id=TestTrackWordsCards.id,
        type=TestTrackWordsCards.type,
        cards=[words_card_entry],
    )


@pytest.fixture(scope='session')
def words_viewed_big_card() -> WordsViewedBigCard:
    return WordsViewedBigCard(
        card_id=TestWordsViewedBigCard.card_id,
        big_card_ids=TestWordsViewedBigCard.big_card_ids,
    )


@pytest.fixture(scope='session')
def words_card_feedback() -> WordsCardFeedback:
    return WordsCardFeedback(
        id=TestWordsCardFeedback.id,
        big_card_id=TestWordsCardFeedback.big_card_id,
        feedback_state=TestWordsCardFeedback.feedback_state,
    )


@pytest.fixture(scope='session')
def catalogue_block_entity(catalogue_category: CatalogueCategory) -> CatalogueBlockEntity:
    return CatalogueBlockEntity(
        id=TestCatalogueBlockEntity.id,
        type=TestCatalogueBlockEntity.type,
        data=catalogue_category,
    )


@pytest.fixture(scope='session')
def catalogue_station(id_: Id, station_result: StationResult) -> CatalogueStation:
    return CatalogueStation(
        id=id_,
        data=station_result,
        block_entity_data_id=TestCatalogueStation.block_entity_data_id,
    )


@pytest.fixture(scope='session')
def track_v2(album: Album, artist: Artist, cover: Cover, fade: Fade) -> TrackV2:
    return TrackV2(
        id=TestTrackV2.id,
        real_id=TestTrackV2.real_id,
        title=TestTrackV2.title,
        version_title=TestTrackV2.version_title,
        type=TestTrackV2.type,
        playable=TestTrackV2.playable,
        duration_ms=TestTrackV2.duration_ms,
        album=album,
        artists=[artist],
        cover=cover,
        artist_cutout_cover=cover,
        fade=fade,
        lyrics_availability=TestTrackV2.lyrics_availability,
        available_for_options=TestTrackV2.available_for_options,
        disclaimers=TestTrackV2.disclaimers,
        child_content=TestTrackV2.child_content,
        remember_position=TestTrackV2.remember_position,
        has_trailer=TestTrackV2.has_trailer,
        track_source=TestTrackV2.track_source,
        pub_date=TestTrackV2.pub_date,
        background_video_id=TestTrackV2.background_video_id,
        ugc_artist_name=TestTrackV2.ugc_artist_name,
    )


@pytest.fixture(scope='session')
def track_v2_error() -> TrackV2Error:
    return TrackV2Error(
        id=TestTrackV2Error.id,
        error=TestTrackV2Error.error,
    )


@pytest.fixture(scope='session')
def tracks_v2(track_v2: TrackV2, track_v2_error: TrackV2Error) -> TracksV2:
    return TracksV2(
        tracks=[track_v2],
        errors=[track_v2_error],
    )


@pytest.fixture(scope='session')
def track_similar_entities(similar_entity_item: SimilarEntityItem) -> TrackSimilarEntities:
    return TrackSimilarEntities(
        items=[similar_entity_item],
    )


@pytest.fixture(scope='session')
def q2v_suggestion_feedback() -> Q2vSuggestionFeedback:
    return Q2vSuggestionFeedback(
        type=TestQ2vSuggestionFeedback.type,
        query=TestQ2vSuggestionFeedback.query,
        suggestions_request_id=TestQ2vSuggestionFeedback.suggestions_request_id,
        position=TestQ2vSuggestionFeedback.position,
        timestamp=TestQ2vSuggestionFeedback.timestamp,
    )


@pytest.fixture(scope='session')
def collection_sync_playlist_revision() -> CollectionSyncPlaylistRevision:
    return CollectionSyncPlaylistRevision(
        uid=TestCollectionSyncPlaylistRevision.uid,
        kind=TestCollectionSyncPlaylistRevision.kind,
        revision=TestCollectionSyncPlaylistRevision.revision,
        snapshot=TestCollectionSyncPlaylistRevision.snapshot,
        all_values_required=TestCollectionSyncPlaylistRevision.all_values_required,
    )


@pytest.fixture(scope='session')
def bookshelf_block(bookshelf_entity: BookshelfEntity) -> BookshelfBlock:
    return BookshelfBlock(
        id=TestBookshelfBlock.id,
        title=TestBookshelfBlock.title,
        type=TestBookshelfBlock.type,
        type_for_from=TestBookshelfBlock.type_for_from,
        view_all_url=TestBookshelfBlock.view_all_url,
        view_all_url_scheme=TestBookshelfBlock.view_all_url_scheme,
        entities=[bookshelf_entity],
    )


@pytest.fixture(scope='session')
def bookshelf_overview(bookshelf_block: BookshelfBlock) -> BookshelfOverview:
    return BookshelfOverview(
        title=TestBookshelfOverview.title,
        blocks=[bookshelf_block],
    )


@pytest.fixture(scope='session')
def continue_listen_shelf(cover: Cover, skeleton_view_all_action: SkeletonViewAllAction) -> ContinueListenShelf:
    return ContinueListenShelf(
        title=TestContinueListenShelf.title,
        book_count=TestContinueListenShelf.book_count,
        podcast_count=TestContinueListenShelf.podcast_count,
        track_count=TestContinueListenShelf.track_count,
        covers=[cover],
        action=skeleton_view_all_action,
    )


@pytest.fixture(scope='session')
def continue_listen_item_data(album: Album, playlist: Playlist, track: Track) -> ContinueListenItemData:
    return ContinueListenItemData(
        album=album,
        playlist=playlist,
        track=track,
        duration_total=TestContinueListenItemData.duration_total,
        duration_left=TestContinueListenItemData.duration_left,
    )


@pytest.fixture(scope='session')
def continue_listen_item(continue_listen_item_data: ContinueListenItemData) -> ContinueListenItem:
    return ContinueListenItem(
        type=TestContinueListenItem.type,
        data=continue_listen_item_data,
    )


@pytest.fixture(scope='session')
def continue_listen(
    continue_listen_item: ContinueListenItem, continue_listen_shelf: ContinueListenShelf
) -> ContinueListen:
    return ContinueListen(
        bookshelf=continue_listen_shelf,
        new_episodes=continue_listen_shelf,
        last_played=continue_listen_item,
    )


@pytest.fixture(scope='session')
def non_music_about_artist() -> NonMusicAboutArtist:
    return NonMusicAboutArtist(
        name=TestNonMusicAboutArtist.name,
    )


@pytest.fixture(scope='session')
def non_music_about(
    content_restrictions: ContentRestrictions, cover: Cover, non_music_about_artist: NonMusicAboutArtist
) -> NonMusicAbout:
    return NonMusicAbout(
        title=TestNonMusicAbout.title,
        description=TestNonMusicAbout.description,
        cover=cover,
        likes_count=TestNonMusicAbout.likes_count,
        content_warning=TestNonMusicAbout.content_warning,
        content_restrictions=content_restrictions,
        artists=[non_music_about_artist],
    )


@pytest.fixture(scope='session')
def non_music_episode_about() -> NonMusicEpisodeAbout:
    return NonMusicEpisodeAbout(
        short_description=TestNonMusicEpisodeAbout.short_description,
    )


@pytest.fixture(scope='session')
def feed_wizard_entry_block(artist: Artist) -> FeedWizardEntryBlock:
    return FeedWizardEntryBlock(
        title=TestFeedWizardEntryBlock.title,
        description=TestFeedWizardEntryBlock.description,
        artists=[artist],
        need_to_pass_wizard=TestFeedWizardEntryBlock.need_to_pass_wizard,
    )


@pytest.fixture(scope='session')
def promotion_preview(promotion: Promotion) -> PromotionPreview:
    return PromotionPreview(
        data=promotion,
    )


@pytest.fixture(scope='session')
def promo_impression() -> PromoImpression:
    return PromoImpression(
        url=TestPromoImpression.url,
        time_ms=TestPromoImpression.time_ms,
    )


@pytest.fixture(scope='session')
def promo_utm() -> PromoUtm:
    return PromoUtm(
        utm_source=TestPromoUtm.utm_source,
        utm_medium=TestPromoUtm.utm_medium,
        utm_campaign=TestPromoUtm.utm_campaign,
        utm_group=TestPromoUtm.utm_group,
        utm_content=TestPromoUtm.utm_content,
        utm_term=TestPromoUtm.utm_term,
    )


@pytest.fixture(scope='session')
def promo_playback_params(promo_utm: PromoUtm) -> PromoPlaybackParams:
    return PromoPlaybackParams(
        yclid=TestPromoPlaybackParams.yclid,
        utm=promo_utm,
    )


@pytest.fixture(scope='session')
def promo_banner_reporting() -> PromoBannerReporting:
    return PromoBannerReporting(
        click_url=TestPromoBannerReporting.click_url,
    )


@pytest.fixture(scope='session')
def promo_banner(
    album: Album,
    artist: Artist,
    cover: Cover,
    promo_banner_reporting: PromoBannerReporting,
    promo_impression: PromoImpression,
    promo_playback_params: PromoPlaybackParams,
) -> PromoBanner:
    return PromoBanner(
        album=album,
        artists=[artist],
        cover=cover,
        cover_content_mode=TestPromoBanner.cover_content_mode,
        advertiser_artist_id=TestPromoBanner.advertiser_artist_id,
        playback_params=promo_playback_params,
        reporting=promo_banner_reporting,
        ad_impressions=promo_impression,
    )


@pytest.fixture(scope='session')
def promo_banners_reporting(promo_impression: PromoImpression) -> PromoBannersReporting:
    return PromoBannersReporting(
        block_render=promo_impression,
        block_impression=promo_impression,
        ad_impressions=promo_impression,
    )


@pytest.fixture(scope='session')
def promo_banners(promo_banner: PromoBanner, promo_banners_reporting: PromoBannersReporting) -> PromoBanners:
    return PromoBanners(
        album_banners=[promo_banner],
        reporting=promo_banners_reporting,
    )


@pytest.fixture(scope='session')
def promo_card_wave() -> PromoCardWave:
    return PromoCardWave(
        title=TestPromoCardWave.title,
        station=TestPromoCardWave.station,
        image_url=TestPromoCardWave.image_url,
    )


@pytest.fixture(scope='session')
def promo_card_button() -> PromoCardButton:
    return PromoCardButton(
        title=TestPromoCardButton.title,
        cover_url=TestPromoCardButton.cover_url,
        deeplink=TestPromoCardButton.deeplink,
    )


@pytest.fixture(scope='session')
def promo_card(promo_card_button: PromoCardButton, promo_card_wave: PromoCardWave) -> PromoCard:
    return PromoCard(
        cover_type=TestPromoCard.cover_type,
        background_image_url=TestPromoCard.background_image_url,
        background_image_description=TestPromoCard.background_image_description,
        button_accent_color=TestPromoCard.button_accent_color,
        custom_wave=promo_card_wave,
        action_button=promo_card_button,
    )


@pytest.fixture(scope='session')
def promo_cards(promo_card: PromoCard) -> PromoCards:
    return PromoCards(
        cards=[promo_card],
    )


@pytest.fixture(scope='session')
def player_informer_track() -> PlayerInformerTrack:
    return PlayerInformerTrack(
        track_id=TestPlayerInformerTrack.track_id,
        artist_ids=TestPlayerInformerTrack.artist_ids,
        album_id=TestPlayerInformerTrack.album_id,
    )


@pytest.fixture(scope='session')
def player_informer_image() -> PlayerInformerImage:
    return PlayerInformerImage(
        url=TestPlayerInformerImage.url,
        is_tintable=TestPlayerInformerImage.is_tintable,
    )


@pytest.fixture(scope='session')
def player_informer_data(player_informer_image: PlayerInformerImage) -> PlayerInformerData:
    return PlayerInformerData(
        text=TestPlayerInformerData.text,
        link_url=TestPlayerInformerData.link_url,
        image=player_informer_image,
    )


@pytest.fixture(scope='session')
def player_informer_concert(concert: Concert) -> PlayerInformerConcert:
    return PlayerInformerConcert(
        concert=concert,
    )


@pytest.fixture(scope='session')
def player_informer_donation(artist_donation_goal: ArtistDonationGoal) -> PlayerInformerDonation:
    return PlayerInformerDonation(
        artist_id=TestPlayerInformerDonation.artist_id,
        tip_url=TestPlayerInformerDonation.tip_url,
        goal=artist_donation_goal,
    )


@pytest.fixture(scope='session')
def player_informer(
    player_informer_concert: PlayerInformerConcert,
    player_informer_data: PlayerInformerData,
    player_informer_donation: PlayerInformerDonation,
) -> PlayerInformer:
    return PlayerInformer(
        type=TestPlayerInformer.type,
        informer_data=player_informer_data,
        concert_data=player_informer_concert,
        donation_data=player_informer_donation,
    )


@pytest.fixture(scope='session')
def player_informer_analytics() -> PlayerInformerAnalytics:
    return PlayerInformerAnalytics(
        segment=TestPlayerInformerAnalytics.segment,
    )


@pytest.fixture(scope='session')
def player_informer_entry(
    player_informer: PlayerInformer, player_informer_analytics: PlayerInformerAnalytics
) -> PlayerInformerEntry:
    return PlayerInformerEntry(
        index_in_batch=TestPlayerInformerEntry.index_in_batch,
        artist_id=TestPlayerInformerEntry.artist_id,
        informer=player_informer,
        error=TestPlayerInformerEntry.error,
        analytics_payload=player_informer_analytics,
    )


@pytest.fixture(scope='session')
def player_informers(player_informer_entry: PlayerInformerEntry) -> PlayerInformers:
    return PlayerInformers(
        informers=[player_informer_entry],
    )


@pytest.fixture(scope='session')
def words_big_card(words_card_source: WordsCardSource) -> WordsBigCard:
    return WordsBigCard(
        id=TestWordsBigCard.id,
        text=TestWordsBigCard.text,
        actions=[words_card_source],
    )


@pytest.fixture(scope='session')
def words_big_card_context() -> WordsBigCardContext:
    return WordsBigCardContext(
        big_card_id=TestWordsBigCardContext.big_card_id,
        track_id=TestWordsBigCardContext.track_id,
        card_id=TestWordsBigCardContext.card_id,
    )


@pytest.fixture(scope='session')
def words_action_payload_data() -> WordsActionPayloadData:
    return WordsActionPayloadData(
        replica_text=TestWordsActionPayloadData.replica_text,
    )


@pytest.fixture(scope='session')
def words_action_payload(words_action_payload_data: WordsActionPayloadData) -> WordsActionPayload:
    return WordsActionPayload(
        type=TestWordsActionPayload.type,
        data=words_action_payload_data,
    )


@pytest.fixture(scope='session')
def skeleton_release(
    album: Album, artist: Artist, cover: Cover, album_trailer_status: AlbumTrailerStatus
) -> SkeletonRelease:
    return SkeletonRelease(
        album=album,
        artists=[artist],
        cover=cover,
        release_date=TestSkeletonRelease.release_date,
        trailer=album_trailer_status,
    )


@pytest.fixture(scope='session')
def skeleton_new_releases(skeleton_release: SkeletonRelease) -> SkeletonNewReleases:
    return SkeletonNewReleases(
        new_releases=[skeleton_release],
    )


@pytest.fixture(scope='session')
def skeleton_artist_release(skeleton_release: SkeletonRelease) -> SkeletonArtistRelease:
    return SkeletonArtistRelease(
        release=skeleton_release,
        presaved=TestSkeletonArtistRelease.presaved,
    )


@pytest.fixture(scope='session')
def skeleton_concerts(concert_feed_item_data: ConcertFeedItemData) -> SkeletonConcerts:
    return SkeletonConcerts(
        concerts=[concert_feed_item_data],
    )


@pytest.fixture(scope='session')
def skeleton_promotion(skeleton_view_all_action: SkeletonViewAllAction) -> SkeletonPromotion:
    return SkeletonPromotion(
        feature_id=TestSkeletonPromotion.feature_id,
        heading=TestSkeletonPromotion.heading,
        title=TestSkeletonPromotion.title,
        subtitle=TestSkeletonPromotion.subtitle,
        image_url=TestSkeletonPromotion.image_url,
        adv_disclaimer=TestSkeletonPromotion.adv_disclaimer,
        action=skeleton_view_all_action,
    )


@pytest.fixture(scope='session')
def skeleton_promotions(skeleton_promotion: SkeletonPromotion) -> SkeletonPromotions:
    return SkeletonPromotions(
        promotions=[skeleton_promotion],
    )


@pytest.fixture(scope='session')
def skeleton_playlist_summary() -> SkeletonPlaylistSummary:
    return SkeletonPlaylistSummary(
        count=TestSkeletonPlaylistSummary.count,
    )


@pytest.fixture(scope='session')
def skeleton_open_playlist(
    playlist: Playlist, track: Track, cover: Cover, skeleton_playlist_summary: SkeletonPlaylistSummary
) -> SkeletonOpenPlaylist:
    return SkeletonOpenPlaylist(
        playlist=playlist,
        tracks=[track],
        cover=cover,
        summary=skeleton_playlist_summary,
    )


@pytest.fixture(scope='session')
def skeleton_artist_pick(playlist: Playlist, artist: Artist) -> SkeletonArtistPick:
    return SkeletonArtistPick(
        playlist=playlist,
        artists=[artist],
    )


@pytest.fixture(scope='session')
def skeleton_collection_card(cover: Cover) -> SkeletonCollectionCard:
    return SkeletonCollectionCard(
        title=TestSkeletonCollectionCard.title,
        count=TestSkeletonCollectionCard.count,
        playlist_uuid=TestSkeletonCollectionCard.playlist_uuid,
        cover=cover,
        track_covers=[cover],
        subtitle_elements=TestSkeletonCollectionCard.subtitle_elements,
    )


@pytest.fixture(scope='session')
def skeleton_likes_and_history(skeleton_collection_card: SkeletonCollectionCard) -> SkeletonLikesAndHistory:
    return SkeletonLikesAndHistory(
        favorites=skeleton_collection_card,
        history=skeleton_collection_card,
    )


@pytest.fixture(scope='session')
def skeleton_wave(wave_colors: WaveColors, wave_agent: WaveAgent, wave: Wave) -> SkeletonWave:
    return SkeletonWave(
        title=TestSkeletonWave.title,
        header=TestSkeletonWave.header,
        station_id=TestSkeletonWave.station_id,
        seeds=TestSkeletonWave.seeds,
        animation_url=TestSkeletonWave.animation_url,
        background_image_url=TestSkeletonWave.background_image_url,
        compact_image_url=TestSkeletonWave.compact_image_url,
        colors=wave_colors,
        agent=wave_agent,
        wave=wave,
    )


@pytest.fixture(scope='session')
def skeleton_waves(skeleton_wave: SkeletonWave) -> SkeletonWaves:
    return SkeletonWaves(
        items=[skeleton_wave],
    )


@pytest.fixture(scope='session')
def skeleton_waves_tab(skeleton_wave: SkeletonWave) -> SkeletonWavesTab:
    return SkeletonWavesTab(
        id=TestSkeletonWavesTab.id,
        title=TestSkeletonWavesTab.title,
        items=[skeleton_wave],
    )


@pytest.fixture(scope='session')
def skeleton_waves_tabs(skeleton_waves_tab: SkeletonWavesTab) -> SkeletonWavesTabs:
    return SkeletonWavesTabs(
        waves=[skeleton_waves_tab],
    )


@pytest.fixture(scope='session')
def skeleton_in_style_tab(cover: Cover, skeleton_release: SkeletonRelease) -> SkeletonInStyleTab:
    return SkeletonInStyleTab(
        id=TestSkeletonInStyleTab.id,
        title=TestSkeletonInStyleTab.title,
        cover=cover,
        items=[skeleton_release],
    )


@pytest.fixture(scope='session')
def skeleton_in_style(skeleton_in_style_tab: SkeletonInStyleTab) -> SkeletonInStyle:
    return SkeletonInStyle(
        in_style_tabs=[skeleton_in_style_tab],
    )


@pytest.fixture(scope='session')
def skeleton_content_tab(landing_item: LandingItem) -> SkeletonContentTab:
    return SkeletonContentTab(
        id=TestSkeletonContentTab.id,
        type=TestSkeletonContentTab.type,
        title=TestSkeletonContentTab.title,
        subtitle=TestSkeletonContentTab.subtitle,
        covers=TestSkeletonContentTab.covers,
        items=[landing_item],
    )


@pytest.fixture(scope='session')
def skeleton_content_tabs(skeleton_content_tab: SkeletonContentTab) -> SkeletonContentTabs:
    return SkeletonContentTabs(
        tabs=[skeleton_content_tab],
    )


@pytest.fixture(scope='session')
def skeleton_collection(landing_item: LandingItem) -> SkeletonCollection:
    return SkeletonCollection(
        liked_albums=[landing_item],
        liked_artists=[landing_item],
        liked_playlists=[landing_item],
        created_playlists=[landing_item],
    )


@pytest.fixture(scope='session')
def skeleton_special_theme() -> SkeletonSpecialTheme:
    return SkeletonSpecialTheme(
        bg_image_url=TestSkeletonSpecialTheme.bg_image_url,
        image_url=TestSkeletonSpecialTheme.image_url,
        text_color=TestSkeletonSpecialTheme.text_color,
        button_color=TestSkeletonSpecialTheme.button_color,
        button_text_color=TestSkeletonSpecialTheme.button_text_color,
    )


@pytest.fixture(scope='session')
def skeleton_special(
    skeleton_view_all_action: SkeletonViewAllAction, skeleton_special_theme: SkeletonSpecialTheme
) -> SkeletonSpecial:
    return SkeletonSpecial(
        id=TestSkeletonSpecial.id,
        title=TestSkeletonSpecial.title,
        subtitle=TestSkeletonSpecial.subtitle,
        button_title=TestSkeletonSpecial.button_title,
        image_url=TestSkeletonSpecial.image_url,
        align=TestSkeletonSpecial.align,
        adv_disclaimer=TestSkeletonSpecial.adv_disclaimer,
        action=skeleton_view_all_action,
        light_theme=skeleton_special_theme,
        dark_theme=skeleton_special_theme,
    )


@pytest.fixture(scope='session')
def skeleton_banner(skeleton_view_all_action: SkeletonViewAllAction) -> SkeletonBanner:
    return SkeletonBanner(
        id=TestSkeletonBanner.id,
        text=TestSkeletonBanner.text,
        button_text=TestSkeletonBanner.button_text,
        action=skeleton_view_all_action,
    )


@pytest.fixture(scope='session')
def skeleton_artist_link(artist_link: ArtistLink) -> SkeletonArtistLink:
    return SkeletonArtistLink(
        link=artist_link,
    )


@pytest.fixture(scope='session')
def skeleton_metro_station() -> SkeletonMetroStation:
    return SkeletonMetroStation(
        title=TestSkeletonMetroStation.title,
        line_color=TestSkeletonMetroStation.line_color,
    )


@pytest.fixture(scope='session')
def skeleton_concert_map() -> SkeletonConcertMap:
    return SkeletonConcertMap(
        image_url=TestSkeletonConcertMap.image_url,
        url=TestSkeletonConcertMap.url,
    )


@pytest.fixture(scope='session')
def skeleton_concert_place(
    skeleton_metro_station: SkeletonMetroStation, skeleton_concert_map: SkeletonConcertMap
) -> SkeletonConcertPlace:
    return SkeletonConcertPlace(
        place=TestSkeletonConcertPlace.place,
        city=TestSkeletonConcertPlace.city,
        address=TestSkeletonConcertPlace.address,
        metro_stations=[skeleton_metro_station],
        map=skeleton_concert_map,
    )


@pytest.fixture(scope='session')
def landing_item_style() -> LandingItemStyle:
    return LandingItemStyle(
        images_layout_type=TestLandingItemStyle.images_layout_type,
        background_color=TestLandingItemStyle.background_color,
        title_color=TestLandingItemStyle.title_color,
    )


@pytest.fixture(scope='session')
def q2v_suggestion() -> Q2vSuggestion:
    return Q2vSuggestion(
        query=TestQ2vSuggestion.query,
    )


@pytest.fixture(scope='session')
def q2v_suggestions(q2v_suggestion: Q2vSuggestion) -> Q2vSuggestions:
    return Q2vSuggestions(
        suggestions_request_id=TestQ2vSuggestions.suggestions_request_id,
        items=[q2v_suggestion],
    )


@pytest.fixture(scope='session')
def skeleton_unknown_block() -> SkeletonUnknownBlock:
    return SkeletonUnknownBlock(
        data=TestSkeletonUnknownBlock.data,
    )
