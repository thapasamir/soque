'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import {
  Calendar,
  Plus,
  Search,
  Globe,
  Sparkles,
  FileText,
  Settings,
  RefreshCw,
  X,
  Loader2,
} from 'lucide-react';
import { Checkbox } from '@/components/ui/checkbox';
import { Switch } from '@/components/ui/switch';
import {
  useGetCalendarEvents,
  useCreatePostFromEvent,
  useCreateAutoDrafts,
  useGetUserCalendarPreferences,
  useUpdateUserCalendarPreferences,
  useSyncCountryEvents,
} from '@/services';
import { CalendarEvent, EventType } from '@/types/calendar';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { format, parseISO } from 'date-fns';
import { toast } from 'sonner';

// Country options
const COUNTRIES = [
  { code: 'NP', name: 'Nepal' },
  { code: 'IN', name: 'India' },
  { code: 'US', name: 'United States' },
  { code: 'GB', name: 'United Kingdom' },
  { code: 'CA', name: 'Canada' },
  { code: 'AU', name: 'Australia' },
  { code: 'DE', name: 'Germany' },
  { code: 'FR', name: 'France' },
  { code: 'JP', name: 'Japan' },
  { code: 'CN', name: 'China' },
];

const EVENT_TYPES: EventType[] = ['festival', 'holiday', 'observance', 'religious', 'national', 'international'];

export default function CalendarPage() {
  const [selectedCountries, setSelectedCountries] = useState<string[]>([]);
  const [selectedEventTypes, setSelectedEventTypes] = useState<EventType[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [showCreatePostDialog, setShowCreatePostDialog] = useState(false);
  const [showPreferencesDialog, setShowPreferencesDialog] = useState(false);
  const [showAutoDraftDialog, setShowAutoDraftDialog] = useState(false);
  const [selectedEvent, setSelectedEvent] = useState<CalendarEvent | null>(null);
  const [postFormData, setPostFormData] = useState({
    title: '',
    content: '',
    caption: '',
    hashtags: [] as string[],
    scheduled_at: '',
    use_event_suggestions: true,
  });

  // Preferences state
  const [preferencesState, setPreferencesState] = useState({
    country_codes: [] as string[],
    event_types: [] as EventType[],
    auto_create_drafts: false,
    auto_draft_event_types: [] as EventType[],
    notification_days_before: 7,
    enable_notifications: true,
  });

  const [syncDateRange, setSyncDateRange] = useState({
    start: format(new Date(), 'yyyy-MM-dd'),
    end: format(new Date(new Date().setFullYear(new Date().getFullYear() + 1)), 'yyyy-MM-dd'),
  });

  // Fetch user preferences
  const { data: preferences, isLoading: preferencesLoading, refetch: refetchPreferences } = useGetUserCalendarPreferences();
  const updatePreferences = useUpdateUserCalendarPreferences();
  const syncCountryEvents = useSyncCountryEvents();

  // Set initial countries from preferences
  useEffect(() => {
    if (preferences?.country_codes && preferences.country_codes.length > 0) {
      setSelectedCountries(preferences.country_codes);
    }
    if (preferences) {
      setPreferencesState({
        country_codes: preferences.country_codes || [],
        event_types: (preferences.event_types as EventType[]) || [],
        auto_create_drafts: preferences.auto_create_drafts || false,
        auto_draft_event_types: (preferences.auto_draft_event_types as EventType[]) || [],
        notification_days_before: preferences.notification_days_before || 7,
        enable_notifications: preferences.enable_notifications !== false,
      });
    }
  }, [preferences]);

  // Build query params - use wider date range
  const currentYear = new Date().getFullYear();
  const queryStartDate = format(new Date(currentYear, 0, 1), 'yyyy-MM-dd');
  const queryEndDate = format(new Date(currentYear + 1, 11, 31), 'yyyy-MM-dd');

  const savedCountryCodes = preferences?.country_codes || [];
  const hasCountriesConfigured = savedCountryCodes.length > 0 || selectedCountries.length > 0;
  const countriesToUse = savedCountryCodes.length > 0 ? savedCountryCodes : selectedCountries;

  const queryParams = {
    start_date: queryStartDate,
    end_date: queryEndDate,
    country_codes: countriesToUse.length > 0 ? countriesToUse : undefined,
    event_types: selectedEventTypes.length > 0 ? selectedEventTypes : undefined,
    search: searchQuery || undefined,
    page: 1,
    limit: 100, // Backend limit is 100
    sort_by: 'event_date' as const,
    sort_order: 'asc' as const,
  };

  // Fetch events
  const { data: eventsData, isLoading: eventsLoading, refetch: refetchEvents } = useGetCalendarEvents(
    hasCountriesConfigured ? queryParams : undefined
  );

  // Debug logging
  useEffect(() => {
    if (eventsData) {
      console.log('📅 Events loaded:', {
        total: eventsData.total,
        showing: eventsData.events?.length || 0,
        countries: countriesToUse,
        firstFew: eventsData.events?.slice(0, 3).map(e => e.name),
      });
    }
  }, [eventsData, countriesToUse]);

  const createPostFromEvent = useCreatePostFromEvent();
  const createAutoDrafts = useCreateAutoDrafts();

  const events = eventsData?.events || [];

  const handleCreatePost = async () => {
    if (!selectedEvent) return;
    try {
      await createPostFromEvent.mutateAsync({
        eventId: selectedEvent.id,
        data: {
          title: postFormData.title || undefined,
          content: postFormData.content || undefined,
          caption: postFormData.caption || undefined,
          hashtags: postFormData.hashtags.length > 0 ? postFormData.hashtags : undefined,
          scheduled_at: postFormData.scheduled_at || undefined,
          use_event_suggestions: postFormData.use_event_suggestions,
          association_type: 'celebration',
        },
      });
      setShowCreatePostDialog(false);
      setSelectedEvent(null);
      setPostFormData({
        title: '',
        content: '',
        caption: '',
        hashtags: [],
        scheduled_at: '',
        use_event_suggestions: true,
      });
    } catch (error) {
      // Error handled by service
    }
  };

  const handleCreateAutoDrafts = async () => {
    try {
      await createAutoDrafts.mutateAsync({
        start_date: queryStartDate,
        end_date: queryEndDate,
        event_types: preferencesState.auto_draft_event_types.length > 0 ? preferencesState.auto_draft_event_types : undefined,
      });
      setShowAutoDraftDialog(false);
    } catch (error) {
      // Error handled by service
    }
  };

  const handleSyncCountry = async (countryCode: string) => {
    try {
      await syncCountryEvents.mutateAsync({
        countryCode,
        year: currentYear,
      });
      setTimeout(() => refetchEvents(), 1000);
    } catch (error) {
      // Error handled by service
    }
  };

  const handleSavePreferences = async () => {
    try {
      const updateData = {
        country_codes: preferencesState.country_codes.length > 0 ? preferencesState.country_codes : [],
        event_types: preferencesState.event_types.length > 0 ? preferencesState.event_types : [],
        auto_create_drafts: preferencesState.auto_create_drafts,
        auto_draft_event_types: preferencesState.auto_draft_event_types.length > 0 ? preferencesState.auto_draft_event_types : [],
        notification_days_before: preferencesState.notification_days_before,
        enable_notifications: preferencesState.enable_notifications,
      };
      
      await updatePreferences.mutateAsync(updateData);
      await refetchPreferences();
      setSelectedCountries(preferencesState.country_codes);
      setSelectedEventTypes(preferencesState.event_types);
      
      if (preferencesState.country_codes.length > 0 && syncDateRange.start && syncDateRange.end) {
        const startYear = new Date(syncDateRange.start).getFullYear();
        const endYear = new Date(syncDateRange.end).getFullYear();
        const yearsToSync: number[] = [];
        for (let year = startYear; year <= endYear; year++) {
          yearsToSync.push(year);
        }
        for (const countryCode of preferencesState.country_codes) {
          for (const year of yearsToSync) {
            try {
              await syncCountryEvents.mutateAsync({ countryCode, year });
            } catch (error) {
              console.error(`Failed to sync ${countryCode} for year ${year}:`, error);
            }
          }
        }
      }
      
      setShowPreferencesDialog(false);
      setTimeout(() => refetchEvents(), 1000);
    } catch (error) {
      console.error('Error saving preferences:', error);
      setShowPreferencesDialog(false);
    }
  };

  const toggleCountry = (countryCode: string) => {
    setPreferencesState((prev) => ({
      ...prev,
      country_codes: prev.country_codes.includes(countryCode)
        ? prev.country_codes.filter((c) => c !== countryCode)
        : [...prev.country_codes, countryCode],
    }));
  };

  const toggleEventType = (eventType: EventType) => {
    setPreferencesState((prev) => ({
      ...prev,
      event_types: prev.event_types.includes(eventType)
        ? prev.event_types.filter((t) => t !== eventType)
        : [...prev.event_types, eventType],
    }));
  };

  const toggleAutoDraftEventType = (eventType: EventType) => {
    setPreferencesState((prev) => ({
      ...prev,
      auto_draft_event_types: prev.auto_draft_event_types.includes(eventType)
        ? prev.auto_draft_event_types.filter((t) => t !== eventType)
        : [...prev.auto_draft_event_types, eventType],
    }));
  };

  const openCreatePostDialog = (event: CalendarEvent) => {
    setSelectedEvent(event);
    setPostFormData({
      title: `Post: ${event.name}`,
      content: event.description || '',
      caption: '',
      hashtags: event.suggested_hashtags || [],
      scheduled_at: event.event_date,
      use_event_suggestions: true,
    });
    setShowCreatePostDialog(true);
  };

  const getEventTypeColor = (type: EventType) => {
    const colors: Record<EventType, string> = {
      festival: 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200',
      holiday: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
      observance: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
      religious: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200',
      national: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
      international: 'bg-indigo-100 text-indigo-800 dark:bg-indigo-900 dark:text-indigo-200',
      custom: 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200',
    };
    return colors[type] || colors.custom;
  };

  if (eventsLoading || preferencesLoading) {
    return <PageLoadingSkeleton />;
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">Calendar Events</h1>
              <p className="text-gray-600 dark:text-gray-400">
                Plan your social media content around cultural events and festivals
              </p>
        </div>
          <div className="flex gap-2">
              <Button variant="outline" onClick={() => setShowPreferencesDialog(true)}>
                <Settings className="mr-2 h-4 w-4" />
                Preferences
            </Button>
              <Button variant="outline" onClick={() => setShowAutoDraftDialog(true)}>
                <Sparkles className="mr-2 h-4 w-4" />
                Auto-Draft
            </Button>
            </div>
          </div>

          {/* Status Bar */}
          {hasCountriesConfigured && (
            <Card className="mb-6 bg-blue-50 dark:bg-blue-950/20 border-blue-200 dark:border-blue-800">
              <CardContent className="pt-4">
                <div className="flex items-center justify-between flex-wrap gap-4">
                  <div className="flex items-center gap-4 flex-wrap">
                    <div>
                      <span className="text-sm font-medium text-gray-600 dark:text-gray-400">Countries:</span>
                      <div className="flex flex-wrap gap-2 mt-1">
                        {countriesToUse.map((code) => {
                          const country = COUNTRIES.find((c) => c.code === code);
                          return (
                            <Badge key={code} variant="secondary" className="bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200">
                              {country?.name || code}
                            </Badge>
                          );
                        })}
                      </div>
                    </div>
                    {selectedEventTypes.length > 0 && (
                      <div>
                        <span className="text-sm font-medium text-gray-600 dark:text-gray-400">Event Types:</span>
                        <div className="flex flex-wrap gap-2 mt-1">
                          {selectedEventTypes.map((type) => (
                            <Badge key={type} variant="outline">
                              {type}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                  <div className="text-sm text-gray-600 dark:text-gray-400">
                    Date Range: {format(new Date(queryStartDate), 'MMM yyyy')} - {format(new Date(queryEndDate), 'MMM yyyy')}
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Filters */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle className="text-lg">Filters & Search</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <Label htmlFor="search">Search Events</Label>
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                    <Input
                      id="search"
                      placeholder="Search events..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="pl-10"
                    />
                  </div>
                </div>
                <div>
                  <Label>Filter by Country</Label>
                  <Select
                    value={selectedCountries.length > 0 ? selectedCountries[0] : ''}
                    onValueChange={(value) => {
                      if (value && !selectedCountries.includes(value)) {
                        setSelectedCountries([...selectedCountries, value]);
                      }
                    }}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Add country filter" />
                    </SelectTrigger>
                    <SelectContent>
                      {COUNTRIES.map((country) => (
                        <SelectItem key={country.code} value={country.code}>
                          {country.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  {selectedCountries.length > 0 && (
                    <div className="flex flex-wrap gap-2 mt-2">
                      {selectedCountries.map((code) => {
                        const country = COUNTRIES.find((c) => c.code === code);
                        return (
                          <Badge key={code} variant="secondary" className="flex items-center gap-1">
                            {country?.name}
                            <button
                              onClick={() => setSelectedCountries(selectedCountries.filter((c) => c !== code))}
                              className="ml-1 hover:text-red-600"
                            >
                              <X className="h-3 w-3" />
                            </button>
                          </Badge>
                        );
                      })}
                    </div>
                  )}
                </div>
                <div>
                  <Label>Filter by Event Type</Label>
                  <Select
                    value={selectedEventTypes.length > 0 ? selectedEventTypes[0] : ''}
                    onValueChange={(value) => {
                      if (value && !selectedEventTypes.includes(value as EventType)) {
                        setSelectedEventTypes([...selectedEventTypes, value as EventType]);
                      }
                    }}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Add event type filter" />
                    </SelectTrigger>
                    <SelectContent>
                      {EVENT_TYPES.map((type) => (
                        <SelectItem key={type} value={type}>
                          {type.charAt(0).toUpperCase() + type.slice(1)}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  {selectedEventTypes.length > 0 && (
                    <div className="flex flex-wrap gap-2 mt-2">
                      {selectedEventTypes.map((type) => (
                        <Badge key={type} variant="secondary" className="flex items-center gap-1">
                          {type}
                          <button
                            onClick={() => setSelectedEventTypes(selectedEventTypes.filter((t) => t !== type))}
                            className="ml-1 hover:text-red-600"
                          >
                            <X className="h-3 w-3" />
                          </button>
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Events List */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                <CardTitle>Cultural Events & Festivals</CardTitle>
                    <CardDescription>
                      {hasCountriesConfigured ? (
                        events.length > 0 ? (
                          <>
                            Showing <strong>{events.length}</strong> of <strong>{eventsData?.total || 0}</strong> events
                            {countriesToUse.length > 0 && (
                              <> for {countriesToUse.map(code => COUNTRIES.find(c => c.code === code)?.name).filter(Boolean).join(', ')}</>
                            )}
                          </>
                        ) : (
                          <>No events found. Try syncing events for your selected countries.</>
                        )
                      ) : (
                        <>Configure your preferences to view events</>
                      )}
                    </CardDescription>
                  </div>
                  {countriesToUse.length > 0 && (
                    <div className="flex gap-2">
                      {countriesToUse.map((code) => (
                        <Button
                          key={code}
                          variant="outline"
                          size="sm"
                          onClick={() => handleSyncCountry(code)}
                          disabled={syncCountryEvents.isPending}
                        >
                          {syncCountryEvents.isPending ? (
                            <Loader2 className="h-4 w-4 animate-spin" />
                          ) : (
                            <RefreshCw className="h-4 w-4" />
                          )}
                          <span className="ml-1">Sync {COUNTRIES.find((c) => c.code === code)?.name}</span>
                        </Button>
                      ))}
                    </div>
                  )}
                </div>
              </CardHeader>
              <CardContent>
                {!hasCountriesConfigured ? (
                  <div className="text-center py-16">
                    <div className="max-w-md mx-auto">
                      <Globe className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                      <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
                        No Countries Configured
                      </h3>
                      <p className="text-gray-600 dark:text-gray-400 mb-6">
                        Please configure your country preferences first to view calendar events and festivals.
                      </p>
                      <Button onClick={() => setShowPreferencesDialog(true)} size="lg" className="gap-2">
                        <Settings className="h-5 w-5" />
                        Configure Preferences
                      </Button>
                    </div>
                  </div>
                ) : eventsLoading ? (
                  <div className="text-center py-12">
                    <Loader2 className="h-8 w-8 text-gray-400 mx-auto mb-4 animate-spin" />
                    <p className="text-gray-600 dark:text-gray-400">Loading events...</p>
                  </div>
                ) : events.length === 0 ? (
                  <div className="text-center py-16">
                    <div className="max-w-md mx-auto">
                      <Calendar className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                      <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                        No Events Found
                      </h3>
                      <p className="text-gray-600 dark:text-gray-400 mb-2">
                        No events found for the selected countries and date range.
                      </p>
                      {countriesToUse.length > 0 && (
                        <>
                          <p className="text-sm text-gray-500 dark:text-gray-500 mb-6">
                            Selected countries: {countriesToUse.map(code => COUNTRIES.find(c => c.code === code)?.name).filter(Boolean).join(', ')}
                          </p>
                          <div className="space-y-3">
                            <p className="text-sm font-medium text-gray-700 dark:text-gray-300">
                              Sync events for your countries:
                            </p>
                            <div className="flex flex-wrap gap-2 justify-center">
                              {countriesToUse.map((code) => {
                                const country = COUNTRIES.find((c) => c.code === code);
                                return (
                                  <Button
                                    key={code}
                                    variant="outline"
                                    size="sm"
                                    onClick={() => handleSyncCountry(code)}
                                    disabled={syncCountryEvents.isPending}
                                  >
                                    {syncCountryEvents.isPending ? (
                                      <Loader2 className="h-4 w-4 animate-spin mr-2" />
                                    ) : (
                                      <RefreshCw className="h-4 w-4 mr-2" />
                                    )}
                                    Sync {country?.name}
                                  </Button>
                                );
                              })}
                            </div>
                            <p className="text-xs text-gray-500 dark:text-gray-400 mt-4">
                              Or configure preferences to auto-sync when saving
                            </p>
                          </div>
                        </>
                      )}
                    </div>
                  </div>
                ) : (
                <div className="space-y-4">
                    {events.map((event) => (
                      <div
                        key={event.id}
                        className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors cursor-pointer"
                        onClick={() => openCreatePostDialog(event)}
                      >
                        <div className="flex items-center gap-4 flex-1">
                          <div className="text-center min-w-[60px]">
                          <div className="text-sm font-medium text-gray-500">
                              {format(parseISO(event.event_date), 'MMM')}
                            </div>
                            <div className="text-2xl font-bold">
                              {format(parseISO(event.event_date), 'd')}
                            </div>
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <h4 className="font-semibold text-lg">{event.name}</h4>
                              <Badge className={getEventTypeColor(event.event_type)}>
                                {event.event_type}
                              </Badge>
                              {event.is_custom && (
                                <Badge variant="outline">Custom</Badge>
                              )}
                            </div>
                            {event.description && (
                              <p className="text-sm text-gray-600 dark:text-gray-400 mb-2 line-clamp-2">
                                {event.description}
                              </p>
                            )}
                            <div className="flex items-center gap-4 text-xs text-gray-500">
                              {event.country_code && (
                                <span className="flex items-center gap-1">
                                  <Globe className="h-3 w-3" />
                                  {COUNTRIES.find((c) => c.code === event.country_code)?.name || event.country_code}
                                </span>
                              )}
                              {event.post_count > 0 && (
                                <span className="flex items-center gap-1">
                                  <FileText className="h-3 w-3" />
                                  {event.post_count} post{event.post_count !== 1 ? 's' : ''}
                                </span>
                              )}
                            </div>
                            {event.suggested_hashtags && event.suggested_hashtags.length > 0 && (
                              <div className="flex flex-wrap gap-1 mt-2">
                                {event.suggested_hashtags.slice(0, 5).map((tag, idx) => (
                                  <Badge key={idx} variant="outline" className="text-xs">
                                    {tag}
                                  </Badge>
                                ))}
                              </div>
                            )}
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Button
                            size="sm"
                            onClick={(e) => {
                              e.stopPropagation();
                              openCreatePostDialog(event);
                            }}
                            disabled={createPostFromEvent.isPending}
                          >
                            <Plus className="h-4 w-4 mr-1" />
                            Create Post
                          </Button>
                      </div>
                    </div>
                  ))}
                </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Sidebar */}
          <div>
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <Button className="w-full" onClick={() => setShowAutoDraftDialog(true)}>
                  <Sparkles className="mr-2 h-4 w-4" />
                  Create Auto-Drafts
                </Button>
                <Button variant="outline" className="w-full" onClick={() => setShowPreferencesDialog(true)}>
                  <Settings className="mr-2 h-4 w-4" />
                  Manage Preferences
                </Button>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Create Post Dialog */}
        <Dialog open={showCreatePostDialog} onOpenChange={setShowCreatePostDialog}>
          <DialogContent className="max-w-2xl">
            <DialogHeader>
              <DialogTitle>Create Post from Event</DialogTitle>
              <DialogDescription>
                Create a social media post based on {selectedEvent?.name}
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div>
                <Label htmlFor="post-title">Title</Label>
                <Input
                  id="post-title"
                  value={postFormData.title}
                  onChange={(e) => setPostFormData({ ...postFormData, title: e.target.value })}
                />
              </div>
              <div>
                <Label htmlFor="post-content">Content</Label>
                <Textarea
                  id="post-content"
                  value={postFormData.content}
                  onChange={(e) => setPostFormData({ ...postFormData, content: e.target.value })}
                  rows={5}
                />
              </div>
              <div>
                <Label htmlFor="post-hashtags">Hashtags</Label>
                <Input
                  id="post-hashtags"
                  value={postFormData.hashtags.join(', ')}
                  onChange={(e) => setPostFormData({ ...postFormData, hashtags: e.target.value.split(',').map(tag => tag.trim()) })}
                />
              </div>
              <div>
                <Label htmlFor="post-scheduled-at">Schedule Date (Optional)</Label>
                <Input
                  id="post-scheduled-at"
                  type="date"
                  value={postFormData.scheduled_at}
                  onChange={(e) => setPostFormData({ ...postFormData, scheduled_at: e.target.value })}
                />
              </div>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setShowCreatePostDialog(false)}>
                Cancel
              </Button>
              <Button onClick={handleCreatePost}>
                <Plus className="mr-2 h-4 w-4" />
                Create Post
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        {/* Auto-Draft Dialog */}
        <Dialog open={showAutoDraftDialog} onOpenChange={setShowAutoDraftDialog}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Create Auto-Draft Posts</DialogTitle>
              <DialogDescription>
                Automatically create draft posts for upcoming events based on your preferences.
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <p className="text-sm text-gray-600">
                Draft posts will be created for event types selected in your preferences, for the current date range.
              </p>
              <Button onClick={handleCreateAutoDrafts} className="w-full">
                <Sparkles className="mr-2 h-4 w-4" />
                Generate Drafts
              </Button>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setShowAutoDraftDialog(false)}>
                Close
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        {/* Preferences Dialog */}
        <Dialog open={showPreferencesDialog} onOpenChange={setShowPreferencesDialog}>
          <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
            <DialogHeader>
              <DialogTitle>Calendar Preferences</DialogTitle>
              <DialogDescription>
                Configure your calendar preferences for auto-drafts and notifications
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-6">
              <div>
                <Label className="text-base font-semibold mb-3 block">Select Countries</Label>
                <div className="grid grid-cols-2 gap-3 max-h-48 overflow-y-auto p-2 border rounded-lg">
                  {COUNTRIES.map((country) => (
                    <div key={country.code} className="flex items-center space-x-2">
                      <Checkbox
                        id={`country-${country.code}`}
                        checked={preferencesState.country_codes.includes(country.code)}
                        onCheckedChange={() => toggleCountry(country.code)}
                      />
                      <label
                        htmlFor={`country-${country.code}`}
                        className="text-sm font-medium leading-none cursor-pointer"
                      >
                        {country.name}
                      </label>
                      </div>
                        ))}
                      </div>
                {preferencesState.country_codes.length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-3">
                    {preferencesState.country_codes.map((code) => {
                      const country = COUNTRIES.find((c) => c.code === code);
                      return (
                        <Badge key={code} variant="secondary" className="flex items-center gap-1">
                          {country?.name}
                          <button
                            onClick={() => toggleCountry(code)}
                            className="ml-1 hover:text-red-600"
                          >
                            <X className="h-3 w-3" />
                          </button>
                        </Badge>
                      );
                    })}
                  </div>
                )}
              </div>

              <div>
                <Label className="text-base font-semibold mb-3 block">Event Types to Show</Label>
                <div className="grid grid-cols-2 gap-3 p-2 border rounded-lg">
                  {EVENT_TYPES.map((type) => (
                    <div key={type} className="flex items-center space-x-2">
                      <Checkbox
                        id={`event-type-${type}`}
                        checked={preferencesState.event_types.includes(type)}
                        onCheckedChange={() => toggleEventType(type)}
                      />
                      <label
                        htmlFor={`event-type-${type}`}
                        className="text-sm font-medium leading-none cursor-pointer capitalize"
                      >
                        {type}
                      </label>
                    </div>
                  ))}
                </div>
              </div>

              <div className="space-y-4 border-t pt-4">
                <div className="flex items-center justify-between">
                  <div className="space-y-0.5">
                    <Label htmlFor="auto-draft" className="text-base font-semibold">
                      Auto-Create Drafts
                    </Label>
                    <p className="text-sm text-gray-500">
                      Automatically create draft posts for selected event types
                    </p>
                  </div>
                  <Switch
                    id="auto-draft"
                    checked={preferencesState.auto_create_drafts}
                    onCheckedChange={(checked) =>
                      setPreferencesState((prev) => ({ ...prev, auto_create_drafts: checked }))
                    }
                  />
                </div>

                {preferencesState.auto_create_drafts && (
                  <div>
                    <Label className="text-sm font-medium mb-2 block">
                      Event Types for Auto-Draft
                    </Label>
                    <div className="grid grid-cols-2 gap-3 p-2 border rounded-lg">
                      {EVENT_TYPES.map((type) => (
                        <div key={type} className="flex items-center space-x-2">
                          <Checkbox
                            id={`auto-draft-${type}`}
                            checked={preferencesState.auto_draft_event_types.includes(type)}
                            onCheckedChange={() => toggleAutoDraftEventType(type)}
                          />
                          <label
                            htmlFor={`auto-draft-${type}`}
                            className="text-sm font-medium leading-none cursor-pointer capitalize"
                          >
                            {type}
                          </label>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div className="space-y-4 border-t pt-4">
                <div className="flex items-center justify-between">
                  <div className="space-y-0.5">
                    <Label htmlFor="notifications" className="text-base font-semibold">
                      Enable Notifications
                    </Label>
                    <p className="text-sm text-gray-500">
                      Get notified before events
                    </p>
                  </div>
                  <Switch
                    id="notifications"
                    checked={preferencesState.enable_notifications}
                    onCheckedChange={(checked) =>
                      setPreferencesState((prev) => ({ ...prev, enable_notifications: checked }))
                    }
                  />
                </div>

                {preferencesState.enable_notifications && (
                  <div>
                    <Label htmlFor="notification-days" className="text-sm font-medium">
                      Notify Days Before Event
                    </Label>
                    <Input
                      id="notification-days"
                      type="number"
                      min="1"
                      max="30"
                      value={preferencesState.notification_days_before}
                      onChange={(e) =>
                        setPreferencesState((prev) => ({
                          ...prev,
                          notification_days_before: parseInt(e.target.value) || 7,
                        }))
                      }
                      className="mt-2"
                    />
                  </div>
                )}
              </div>

              {preferencesState.country_codes.length > 0 && (
                <div className="space-y-4 border-t pt-4">
                  <div>
                    <Label className="text-base font-semibold mb-3 block">
                      Sync Events Date Range
                    </Label>
                    <p className="text-sm text-gray-500 mb-4">
                      Select the date range for syncing events when you save preferences.
                    </p>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <Label htmlFor="sync-start-date" className="text-sm font-medium">
                          Start Date
                        </Label>
                        <Input
                          id="sync-start-date"
                          type="date"
                          value={syncDateRange.start}
                          onChange={(e) =>
                            setSyncDateRange((prev) => ({ ...prev, start: e.target.value }))
                          }
                          className="mt-2"
                        />
                      </div>
                      <div>
                        <Label htmlFor="sync-end-date" className="text-sm font-medium">
                          End Date
                        </Label>
                        <Input
                          id="sync-end-date"
                          type="date"
                          value={syncDateRange.end}
                          onChange={(e) =>
                            setSyncDateRange((prev) => ({ ...prev, end: e.target.value }))
                          }
                          className="mt-2"
                          min={syncDateRange.start}
                        />
                      </div>
                    </div>
          </div>
        </div>
              )}
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setShowPreferencesDialog(false)}>
                Cancel
              </Button>
              <Button
                onClick={handleSavePreferences}
                disabled={updatePreferences.isPending || syncCountryEvents.isPending}
              >
                {updatePreferences.isPending || syncCountryEvents.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    {updatePreferences.isPending ? 'Saving...' : 'Syncing Events...'}
                  </>
                ) : (
                  <>
                    <RefreshCw className="mr-2 h-4 w-4" />
                    Save Preferences and Sync Data
                  </>
                )}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>
    </div>
  );
}
