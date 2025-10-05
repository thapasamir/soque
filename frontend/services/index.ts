/**
 * Unified Services Export
 * All API services and hooks are exported from here
 */

// Auth exports
export { AuthService } from './auth/auth.service';
export {
  useLogin,
  useRegister,
  useLogout,
  useGetCurrentUser,
  useRefreshToken,
  useForgotPassword,
  useResetPassword,
} from './auth/auth.hooks';

// Posts exports
export { PostsService } from './posts/posts.service';
export {
  useGetPosts,
  useGetPost,
  useCreatePost,
  useUpdatePost,
  useDeletePost,
  usePublishPost,
  useGetPostStats,
  useUploadMedia,
  useUploadMultipleMedia,
  useDeleteMedia,
} from './posts/posts.hooks';

// Social Accounts exports
export { SocialAccountsService } from './social-accounts/social-accounts.service';
export {
  useGetUserSocialAccounts,
  useGetSocialAccountSummary,
  useGetSocialAccountById,
  useUpdateSocialAccount,
  useDisconnectSocialAccount,
  useRefreshAccountToken,
  useInitiateOAuth,
  useHandleOAuthCallback,
  useGetUserFacebookPages,
  useGetPagesByAccount,
  useSyncFacebookPages,
} from './social-accounts/social-accounts.hooks';

// Organization exports
export { OrganizationService } from './organization/organization.service';
export {
  useGetOrganizations,
  useGetOrganization,
  useGetUserOrganizations,
  useGetUserPendingRequests,
  useGetOrganizationMembers,
  useGetPendingInvitations,
  useCreateOrganization,
  useUpdateOrganization,
    useJoinOrganization,
    useLeaveOrganization,
    useAcceptOrRejectInvitation,
    useInviteMember,
    useUpdateMemberRole,
  } from './organization/organization.hooks';

// Calendar exports
export { CalendarService } from './calendar/calendar.service';
export {
  useGetCalendarEvents,
  useGetCalendarEvent,
  useCreateCalendarEvent,
  useUpdateCalendarEvent,
  useDeleteCalendarEvent,
  useCreatePostFromEvent,
  useCreateAutoDrafts,
  useGetUserCalendarPreferences,
  useUpdateUserCalendarPreferences,
  useSyncCountryEvents,
} from './calendar/calendar.hooks';
