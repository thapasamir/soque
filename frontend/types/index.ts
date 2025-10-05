// Re-export all interfaces for easy importing
export * from './user'
export * from './organization'
export * from './calendar'
export * from './common'

// Export post types (excluding PlatformConfig to avoid conflict, will export it separately)
export type {
  MediaFile,
  MediaUploadResponse,
  MediaResponse,
  FacebookPlatformConfig,
  InstagramPlatformConfig,
  TwitterPlatformConfig,
  PlatformTarget,
  PlatformPostResponse,
  Post,
  PostStatus,
  CreatePostRequest,
  UpdatePostRequest,
  PostQueryParams,
  PostListResponse,
  PostPublishResponse,
  DailyStats,
  PlatformStats,
  PostStatsResponse
} from './post'

// Export PlatformConfig from post as the primary type (union type)
export type { PlatformConfig } from './post'

// Export social-account types (excluding PlatformConfig to avoid conflict)
export type {
  SocialPlatform,
  SocialAccountStatus,
  SocialAccountMetadata,
  SocialAccount,
  SocialPlatformStats,
  SocialAccountSummary,
  OAuthInitiateRequest,
  OAuthInitiateResponse,
  OAuthCallbackRequest,
  OAuthCallbackResponse,
  SocialAccountUpdateRequest,
  FacebookPage,
  FacebookPageListResponse,
  FacebookPageSyncResponse
} from './social-account'

// Export social-account PlatformConfig with an alias
export type { PlatformConfig as SocialAccountPlatformConfig } from './social-account'
