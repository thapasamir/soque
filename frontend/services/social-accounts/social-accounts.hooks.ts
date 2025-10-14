import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  SocialAccountUpdateRequest,
  OAuthInitiateRequest,
  OAuthCallbackRequest,
} from '@/types/social-account';
import { SocialAccountsService } from './social-accounts.service';

// Query keys
const SOCIAL_ACCOUNT_KEYS = {
  all: ['social-accounts'] as const,
  lists: () => [...SOCIAL_ACCOUNT_KEYS.all, 'list'] as const,
  list: () => [...SOCIAL_ACCOUNT_KEYS.lists()] as const,
  details: () => [...SOCIAL_ACCOUNT_KEYS.all, 'detail'] as const,
  detail: (id: number) => [...SOCIAL_ACCOUNT_KEYS.details(), id] as const,
  summary: () => [...SOCIAL_ACCOUNT_KEYS.all, 'summary'] as const,
};

const FB_PAGES_KEYS = {
  all: ['facebook-pages'] as const,
  lists: () => [...FB_PAGES_KEYS.all, 'list'] as const,
  byAccount: (accountId: number) => [...FB_PAGES_KEYS.lists(), accountId] as const,
};

/**
 * Hook to get all user's social accounts
 */
export const useGetUserSocialAccounts = () => {
  return useQuery({
    queryKey: SOCIAL_ACCOUNT_KEYS.list(),
    queryFn: () => SocialAccountsService.getUserAccounts(),
  });
};

/**
 * Hook to get social accounts summary
 */
export const useGetSocialAccountSummary = () => {
  return useQuery({
    queryKey: SOCIAL_ACCOUNT_KEYS.summary(),
    queryFn: () => SocialAccountsService.getUserSummary(),
  });
};

/**
 * Hook to get specific social account by ID
 */
export const useGetSocialAccountById = (accountId: number) => {
  return useQuery({
    queryKey: SOCIAL_ACCOUNT_KEYS.detail(accountId),
    queryFn: () => SocialAccountsService.getAccountById(accountId),
    enabled: !!accountId,
  });
};

/**
 * Hook to update social account
 */
export const useUpdateSocialAccount = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ accountId, data }: { accountId: number; data: SocialAccountUpdateRequest }) =>
      SocialAccountsService.updateAccount(accountId, data),
    onSuccess: (_, { accountId }) => {
      queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.detail(accountId) });
      queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.list() });
      queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.summary() });
    },
  });
};

/**
 * Hook to disconnect social account
 */
export const useDisconnectSocialAccount = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (accountId: number) => SocialAccountsService.disconnectAccount(accountId),
    onSuccess: (_, accountId) => {
      queryClient.removeQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.detail(accountId) });
      queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.list() });
      queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.summary() });
    },
  });
};

/**
 * Hook to refresh account token
 */
export const useRefreshAccountToken = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (accountId: number) => SocialAccountsService.refreshAccountToken(accountId),
    onSuccess: (_, accountId) => {
      queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.detail(accountId) });
      queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.list() });
    },
  });
};

/**
 * Hook to initiate OAuth flow
 */
export const useInitiateOAuth = () => {
  return useMutation({
    mutationFn: (request: OAuthInitiateRequest) => SocialAccountsService.initiateOAuth(request),
  });
};

/**
 * Hook to handle OAuth callback
 */
export const useHandleOAuthCallback = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: OAuthCallbackRequest) => SocialAccountsService.handleOAuthCallback(request),
    onSuccess: (data) => {
      if (data.success) {
        queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.list() });
        queryClient.invalidateQueries({ queryKey: SOCIAL_ACCOUNT_KEYS.summary() });
      }
    },
  });
};

/**
 * Hook to get all user's Facebook pages
 */
export const useGetUserFacebookPages = () => {
  return useQuery({
    queryKey: FB_PAGES_KEYS.lists(),
    queryFn: () => SocialAccountsService.getUserFacebookPages(),
    retry: 1,
  });
};

/**
 * Hook to get Facebook pages by account
 */
export const useGetPagesByAccount = (socialAccountId: number) => {
  return useQuery({
    queryKey: FB_PAGES_KEYS.byAccount(socialAccountId),
    queryFn: () => SocialAccountsService.getPagesByAccount(socialAccountId),
    enabled: !!socialAccountId,
  });
};

/**
 * Hook to sync Facebook pages
 */
export const useSyncFacebookPages = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (socialAccountId: number) => SocialAccountsService.syncFacebookPages(socialAccountId),
    onSuccess: (_, socialAccountId) => {
      queryClient.invalidateQueries({ queryKey: FB_PAGES_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: FB_PAGES_KEYS.byAccount(socialAccountId) });
    },
  });
};

