import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  CalendarEvent,
  CalendarEventListParams,
  CreateCalendarEventRequest,
  UpdateCalendarEventRequest,
  CreatePostFromEventRequest,
  AutoDraftRequest,
  UserCalendarPreferences,
  UpdateUserCalendarPreferencesRequest,
} from '@/types/calendar';
import { CalendarService } from './calendar.service';

// Query keys
const CALENDAR_KEYS = {
  all: ['calendar'] as const,
  events: () => [...CALENDAR_KEYS.all, 'events'] as const,
  eventList: (params?: CalendarEventListParams) => [...CALENDAR_KEYS.events(), 'list', params] as const,
  event: (id: number) => [...CALENDAR_KEYS.events(), id] as const,
  preferences: () => [...CALENDAR_KEYS.all, 'preferences'] as const,
};

/**
 * Hook to get list of calendar events
 */
export const useGetCalendarEvents = (params?: CalendarEventListParams) => {
  return useQuery({
    queryKey: CALENDAR_KEYS.eventList(params),
    queryFn: () => CalendarService.getEvents(params),
    enabled: !!params, // Only fetch if params are provided
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to get single calendar event
 */
export const useGetCalendarEvent = (eventId: number) => {
  return useQuery({
    queryKey: CALENDAR_KEYS.event(eventId),
    queryFn: () => CalendarService.getEvent(eventId),
    enabled: !!eventId,
  });
};

/**
 * Hook to create a custom calendar event
 */
export const useCreateCalendarEvent = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateCalendarEventRequest) => CalendarService.createEvent(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.events() });
    },
  });
};

/**
 * Hook to update a calendar event
 */
export const useUpdateCalendarEvent = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ eventId, data }: { eventId: number; data: UpdateCalendarEventRequest }) =>
      CalendarService.updateEvent(eventId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.events() });
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.event(variables.eventId) });
    },
  });
};

/**
 * Hook to delete a calendar event
 */
export const useDeleteCalendarEvent = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (eventId: number) => CalendarService.deleteEvent(eventId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.events() });
    },
  });
};

/**
 * Hook to create a post from an event
 */
export const useCreatePostFromEvent = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ eventId, data }: { eventId: number; data: Omit<CreatePostFromEventRequest, 'event_id'> }) =>
      CalendarService.createPostFromEvent(eventId, data),
    onSuccess: () => {
      // Invalidate posts and calendar events
      queryClient.invalidateQueries({ queryKey: ['posts'] });
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.events() });
    },
  });
};

/**
 * Hook to create auto-draft posts
 */
export const useCreateAutoDrafts = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: AutoDraftRequest) => CalendarService.createAutoDrafts(data),
    onSuccess: () => {
      // Invalidate posts and calendar events
      queryClient.invalidateQueries({ queryKey: ['posts'] });
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.events() });
    },
  });
};

/**
 * Hook to get user calendar preferences
 */
export const useGetUserCalendarPreferences = () => {
  return useQuery({
    queryKey: CALENDAR_KEYS.preferences(),
    queryFn: () => CalendarService.getUserPreferences(),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to update user calendar preferences
 */
export const useUpdateUserCalendarPreferences = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: UpdateUserCalendarPreferencesRequest) => CalendarService.updateUserPreferences(data),
    onSuccess: (data) => {
      // Update the cache with the new data immediately
      queryClient.setQueryData(CALENDAR_KEYS.preferences(), data);
      // Also invalidate to ensure fresh data on next fetch
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.preferences() });
      // Invalidate events since preferences affect filtering
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.events() });
    },
  });
};

/**
 * Hook to sync country events
 */
export const useSyncCountryEvents = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ countryCode, year }: { countryCode: string; year?: number }) =>
      CalendarService.syncCountryEvents(countryCode, year),
    onSuccess: () => {
      // Invalidate events to refresh the list
      queryClient.invalidateQueries({ queryKey: CALENDAR_KEYS.events() });
    },
  });
};

