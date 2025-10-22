/**
 * Calendar Event Types
 */

export type EventType = 'festival' | 'holiday' | 'observance' | 'custom' | 'religious' | 'national' | 'international';

export interface CalendarEvent {
  id: number;
  name: string;
  description?: string;
  event_date: string; // ISO date string
  end_date?: string; // ISO date string
  country_code?: string; // ISO country code (e.g., 'NP', 'IN', 'US')
  region?: string;
  event_type: EventType;
  is_recurring: boolean;
  suggested_hashtags: string[];
  suggested_content_themes: string[];
  cultural_significance?: string;
  is_custom: boolean;
  user_id?: number; // created_by_user_id
  created_at: string;
  updated_at?: string;
  post_count: number;
}

export interface CalendarEventListResponse {
  events: CalendarEvent[];
  total: number;
  page: number;
  limit: number;
  total_pages: number;
}

export interface CreateCalendarEventRequest {
  name: string;
  description?: string;
  event_date: string; // ISO date string
  end_date?: string;
  country_code?: string;
  region?: string;
  event_type: EventType;
  is_recurring?: boolean;
  suggested_hashtags?: string[];
  suggested_content_themes?: string[];
  cultural_significance?: string;
}

export interface UpdateCalendarEventRequest {
  name?: string;
  description?: string;
  event_date?: string;
  end_date?: string;
  country_code?: string;
  region?: string;
  event_type?: EventType;
  is_recurring?: boolean;
  suggested_hashtags?: string[];
  suggested_content_themes?: string[];
  cultural_significance?: string;
}

export interface CalendarEventListParams {
  start_date?: string; // ISO date string
  end_date?: string; // ISO date string
  country_codes?: string[]; // Array of country codes
  region?: string;
  event_types?: EventType[];
  search?: string;
  page?: number;
  limit?: number;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

export interface CreatePostFromEventRequest {
  event_id: number;
  title?: string;
  content?: string;
  caption?: string;
  hashtags?: string[];
  platforms?: any[]; // PlatformTarget types
  scheduled_at?: string; // ISO datetime string
  organization_id?: number;
  association_type?: 'announcement' | 'celebration' | 'wrap-up' | 'auto-draft';
  use_event_suggestions?: boolean;
}

export interface AutoDraftRequest {
  event_ids?: number[];
  event_types?: EventType[];
  start_date?: string;
  end_date?: string;
  days_ahead?: number;
}

export interface AutoDraftResult {
  created_count: number;
  event_ids: number[];
  message: string;
}

export interface UserCalendarPreferences {
  id: number;
  user_id: number;
  country_codes: string[];
  event_types: EventType[];
  auto_create_drafts: boolean;
  auto_draft_event_types: EventType[];
  notification_days_before: number;
  enable_notifications: boolean;
  created_at: string;
  updated_at?: string;
}

export interface UpdateUserCalendarPreferencesRequest {
  country_codes?: string[];
  event_types?: EventType[];
  auto_create_drafts?: boolean;
  auto_draft_event_types?: EventType[];
  notification_days_before?: number;
  enable_notifications?: boolean;
}

export interface SyncCountryEventsResult {
  synced: boolean;
  message: string;
  existing_count: number;
  new_count: number;
  skipped_count?: number;
  total_fetched?: number;
  error?: string;
}









