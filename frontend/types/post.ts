import { BaseEntity, PaginationParams } from './common'

// Media interfaces
export interface MediaFile {
  file_id: string
  file_url: string
  media_type: 'image' | 'video'
  file_name?: string
}

export interface MediaUploadResponse {
  file_id: string
  file_url: string
  file_name: string
  media_type: string
  file_size: number
  mime_type: string
}

export interface MediaResponse {
  id: number
  file_url: string
  media_type: string
  file_name?: string
  file_size?: number
  mime_type?: string
  order_index: number
}

// Platform configuration types
export interface FacebookPlatformConfig {
  type: 'facebook'
  account_id: number
  page_ids: string[]
}

export interface InstagramPlatformConfig {
  type: 'instagram'
  account_id: number
  // Future Instagram-specific configuration fields can be added here
}

export interface TwitterPlatformConfig {
  type: 'twitter'
  account_id: number
  // Future Twitter-specific configuration fields can be added here
}

// Union type for all platform configurations
export type PlatformConfig = FacebookPlatformConfig | InstagramPlatformConfig | TwitterPlatformConfig

// Platform target for posting
export interface PlatformTarget {
  platform: string
  platform_config: PlatformConfig
}

// Platform post response
export interface PlatformPostResponse {
  id: number
  platform: string
  social_account_id: number
  platform_post_id?: string
  status: string
  error_message?: string
  published_at?: string
  facebook_page_id?: string // For Facebook posts (derived from platform_config for backward compatibility)
  platform_config?: PlatformConfig // Full platform configuration
}

// Main post interface
export interface Post {
  id: number
  user_id: number
  title: string
  content: string
  caption?: string
  hashtags: string[]
  status: PostStatus
  scheduled_at?: string
  published_at?: string
  created_at: string
  updated_at: string
  media: MediaResponse[]
  platform_posts: PlatformPostResponse[]
}

export enum PostStatus {
  DRAFT = 'draft',
  SCHEDULED = 'scheduled',
  PUBLISHING = 'publishing',
  PUBLISHED = 'published',
  FAILED = 'failed',
  CANCELLED = 'cancelled'
}

// Note: SocialPlatform enum is defined in social-account.ts to avoid conflicts

// Request interfaces
export interface CreatePostRequest {
  title: string
  content: string
  caption?: string
  hashtags: string[]
  platforms?: PlatformTarget[] // Optional - can be added later via update
  media_files?: MediaFile[]
  scheduled_at?: string
}

export interface UpdatePostRequest {
  title?: string
  content?: string
  caption?: string
  hashtags?: string[]
  platforms?: PlatformTarget[]
  media_files?: MediaFile[]
  scheduled_at?: string
}

export interface PostQueryParams extends PaginationParams {
  status?: string
  platform?: string
  start_date?: string
  end_date?: string
  search?: string
}

// Response interfaces
export interface PostListResponse {
  posts: Post[]
  total: number
  page: number
  limit: number
  total_pages: number
}

export interface PostPublishResponse {
  post_id: number
  status: string
  task_id?: string // Celery task ID
  platform_results: Array<{
    platform: string
    success: boolean
    message?: string
    platform_post_id?: string
  }>
  success_count: number
  error_count: number
  errors: string[]
  message?: string
}

export interface DailyStats {
  date: string
  total: number
  published: number
  scheduled: number
  draft: number
  failed: number
}

export interface PlatformStats {
  total: number
  published: number
}

export interface PostStatsResponse {
  total_posts: number
  draft_posts: number
  scheduled_posts: number
  published_posts: number
  failed_posts: number
  daily_stats?: DailyStats[]
  platform_stats?: Record<string, PlatformStats>
}
