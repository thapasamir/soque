export enum SocialPlatform {
  FACEBOOK = "facebook",
  INSTAGRAM = "instagram",
  TWITTER = "twitter",
}

export enum SocialAccountStatus {
  ACTIVE = "active",
  INACTIVE = "inactive", 
  EXPIRED = "expired",
  ERROR = "error",
}

// Simplified metadata interface
export interface SocialAccountMetadata {
  profile_info: {
    profile_picture_url?: string;
    verified?: boolean;
    external_url?: string;
  };
  statistics: {
    follower_count?: number;
    fan_count?: number;
  };
  business_info: {
    category?: string;
  };
  platform_specific: {
    platform_id: string;
    username?: string;
    account_type?: string;  // For Instagram: BUSINESS, CREATOR, or undefined
  };
  last_updated: string;
  data_source: string;
}

export interface SocialAccount {
  id: number;
  platform: SocialPlatform;
  platform_user_id: string;
  username: string;
  display_name?: string;
  status: SocialAccountStatus;
  is_active: boolean;
  created_at: string;
  updated_at?: string;
  account_metadata?: SocialAccountMetadata;
}

export interface SocialPlatformStats {
  platform: SocialPlatform;
  total_accounts: number;
  active_accounts: number;
  inactive_accounts: number;
  error_accounts: number;
}

export interface SocialAccountSummary {
  total_accounts: number;
  platforms: SocialPlatformStats[];
  recent_connections: SocialAccount[];
}

export interface OAuthInitiateRequest {
  platform: SocialPlatform;
  redirect_uri: string;
  scopes?: string;
}

export interface OAuthInitiateResponse {
  authorization_url: string;
  state: string;
  platform: SocialPlatform;
}

export interface OAuthCallbackRequest {
  platform: SocialPlatform;
  code: string;
  state: string;
  redirect_uri: string;
  error?: string;
  error_description?: string;
}

export interface OAuthCallbackResponse {
  success: boolean;
  account?: SocialAccount;
  error?: string;
  message: string;
}

export interface SocialAccountUpdateRequest {
  is_active?: boolean;
  status?: SocialAccountStatus;
}

// Facebook Pages interfaces
export interface FacebookPage {
  id: number;
  social_account_id: number;
  page_id: string;
  name: string;
  username?: string;
  category?: string;
  fan_count?: number;
  picture_url?: string;
  cover_url?: string;
  link?: string;
  about?: string;
  website?: string;
  is_verified: boolean;
  is_active: boolean;
  created_at: string;
  updated_at?: string;
}

export interface FacebookPageListResponse {
  pages: FacebookPage[];
  total: number;
}

export interface FacebookPageSyncResponse {
  synced_pages: FacebookPage[];
  total_synced: number;
  message: string;
}

// Platform configuration for UI display
export interface PlatformConfig {
  id: SocialPlatform;
  name: string;
  description: string;
  icon: string;
  color: string;
  bgColor: string;
  features: string[];
}