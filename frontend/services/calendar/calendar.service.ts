import apiClient from '@/lib/api-client';
import { apiRequest } from '@/lib/api-error-handler';
import { toast } from 'sonner';
import {
  CalendarEvent,
  CalendarEventListResponse,
  CreateCalendarEventRequest,
  UpdateCalendarEventRequest,
  CalendarEventListParams,
  CreatePostFromEventRequest,
  AutoDraftRequest,
  AutoDraftResult,
  UserCalendarPreferences,
  UpdateUserCalendarPreferencesRequest,
  SyncCountryEventsResult,
} from '@/types/calendar';
import { Post } from '@/types/post';

/**
 * Calendar Service
 * Handles all calendar event-related API calls
 */
export class CalendarService {
  private static readonly BASE_PATH = '/calendar';

  /**
   * Get list of calendar events with filters
   */
  static async getEvents(params?: CalendarEventListParams): Promise<CalendarEventListResponse> {
    try {
      // Build query string from params
      const queryParams: Record<string, any> = {};
      
      if (params?.start_date) queryParams.start_date = params.start_date;
      if (params?.end_date) queryParams.end_date = params.end_date;
      if (params?.country_codes && params.country_codes.length > 0) {
        queryParams.country_codes = params.country_codes.join(',');
      }
      if (params?.region) queryParams.region = params.region;
      if (params?.event_types && params.event_types.length > 0) {
        queryParams.event_types = params.event_types.join(',');
      }
      if (params?.search) queryParams.search = params.search;
      if (params?.page) queryParams.page = params.page;
      if (params?.limit) queryParams.limit = params.limit;
      if (params?.sort_by) queryParams.sort_by = params.sort_by;
      if (params?.sort_order) queryParams.sort_order = params.sort_order;

      const response = await apiClient.get<{ status: string; data: CalendarEventListResponse; message: string }>(
        `${this.BASE_PATH}/events`,
        { params: queryParams }
      );

      if (response.data.status === 'SUCCESS') {
        return response.data.data;
      }
      throw new Error(response.data.message || 'Failed to fetch events');
    } catch (error: any) {
      console.error('Error fetching calendar events:', error);
      throw error;
    }
  }

  /**
   * Get single calendar event by ID
   */
  static async getEvent(eventId: number): Promise<CalendarEvent> {
    return apiRequest<CalendarEvent>(
      () => apiClient.get(`${this.BASE_PATH}/events/${eventId}`)
    );
  }

  /**
   * Create a custom calendar event
   */
  static async createEvent(data: CreateCalendarEventRequest): Promise<CalendarEvent> {
    return apiRequest<CalendarEvent>(
      () => apiClient.post(`${this.BASE_PATH}/events`, data),
      { successMessage: 'Event created successfully', showSuccessToast: true }
    );
  }

  /**
   * Update a calendar event (only custom events)
   */
  static async updateEvent(eventId: number, data: UpdateCalendarEventRequest): Promise<CalendarEvent> {
    return apiRequest<CalendarEvent>(
      () => apiClient.put(`${this.BASE_PATH}/events/${eventId}`, data),
      { successMessage: 'Event updated successfully', showSuccessToast: true }
    );
  }

  /**
   * Delete a calendar event (only custom events)
   */
  static async deleteEvent(eventId: number): Promise<void> {
    return apiRequest<void>(
      () => apiClient.delete(`${this.BASE_PATH}/events/${eventId}`),
      { successMessage: 'Event deleted successfully', showSuccessToast: true }
    );
  }

  /**
   * Create a post from a calendar event
   */
  static async createPostFromEvent(eventId: number, data: Omit<CreatePostFromEventRequest, 'event_id'>): Promise<{ post: any; event: CalendarEvent }> {
    try {
      const response = await apiClient.post<{ status: string; data: { post: any; event: CalendarEvent }; message: string }>(
        `${this.BASE_PATH}/events/${eventId}/create-post`,
        { ...data, event_id: eventId }
      );

      if (response.data.status === 'SUCCESS') {
        toast.success('Post created from event successfully');
        return response.data.data;
      }
      throw new Error(response.data.message || 'Failed to create post');
    } catch (error: any) {
      if (error.response?.data?.message) {
        toast.error(error.response.data.message);
      } else {
        toast.error('Failed to create post from event');
      }
      throw error;
    }
  }

  /**
   * Create automatic draft posts for events
   */
  static async createAutoDrafts(data: AutoDraftRequest): Promise<AutoDraftResult> {
    try {
      const response = await apiClient.post<{ status: string; data: AutoDraftResult; message: string }>(
        `${this.BASE_PATH}/auto-draft`,
        data
      );

      if (response.data.status === 'SUCCESS') {
        toast.success(response.data.data.message || 'Draft posts created successfully');
        return response.data.data;
      }
      throw new Error(response.data.message || 'Failed to create drafts');
    } catch (error: any) {
      if (error.response?.data?.message) {
        toast.error(error.response.data.message);
      } else {
        toast.error('Failed to create draft posts');
      }
      throw error;
    }
  }

  /**
   * Get user calendar preferences
   */
  static async getUserPreferences(): Promise<UserCalendarPreferences> {
    try {
      const response = await apiClient.get<{ status: string; data: UserCalendarPreferences; message: string }>(
        `${this.BASE_PATH}/preferences`
      );

      if (response.data.status === 'SUCCESS') {
        return response.data.data;
      }
      throw new Error(response.data.message || 'Failed to fetch preferences');
    } catch (error: any) {
      console.error('Error fetching user preferences:', error);
      throw error;
    }
  }

  /**
   * Update user calendar preferences
   */
  static async updateUserPreferences(data: UpdateUserCalendarPreferencesRequest): Promise<UserCalendarPreferences> {
    try {
      const response = await apiClient.put<{ status: string; data: UserCalendarPreferences; message: string }>(
        `${this.BASE_PATH}/preferences`,
        data
      );

      if (response.data.status === 'SUCCESS') {
        toast.success('Preferences updated successfully');
        return response.data.data;
      }
      throw new Error(response.data.message || 'Failed to update preferences');
    } catch (error: any) {
      if (error.response?.data?.message) {
        toast.error(error.response.data.message);
      } else {
        toast.error('Failed to update preferences');
      }
      throw error;
    }
  }

  /**
   * Sync events for a country from external API
   */
  static async syncCountryEvents(countryCode: string, year?: number): Promise<SyncCountryEventsResult> {
    try {
      const params: Record<string, any> = {};
      if (year) params.year = year;

      const response = await apiClient.post<{ status: string; data: SyncCountryEventsResult; message: string }>(
        `${this.BASE_PATH}/sync/${countryCode}`,
        {},
        { params }
      );

      if (response.data.status === 'SUCCESS') {
        const result = response.data.data;
        if (result.synced) {
          toast.success(result.message || `Synced ${result.new_count} events for ${countryCode}`);
        } else {
          toast.info(result.message || `Events already exist for ${countryCode}`);
        }
        return result;
      }
      throw new Error(response.data.message || 'Failed to sync events');
    } catch (error: any) {
      if (error.response?.data?.message) {
        toast.error(error.response.data.message);
      } else {
        toast.error(`Failed to sync events for ${countryCode}`);
      }
      throw error;
    }
  }
}

