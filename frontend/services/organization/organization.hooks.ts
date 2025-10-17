import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { OrganizationService } from './organization.service';
import {
  Organization,
  OrganizationMember,
  OrganizationListParams,
  CreateOrganizationRequest,
  UpdateOrganizationRequest,
  OrganizationJoinRequest,
  OrganizationLeaveRequest,
  OrganizationInviteRequest,
} from '@/types/organization';

// Query keys
export const ORGANIZATION_KEYS = {
  all: ['organizations'] as const,
  lists: () => [...ORGANIZATION_KEYS.all, 'list'] as const,
  list: (params?: OrganizationListParams) => [...ORGANIZATION_KEYS.lists(), params] as const,
  details: () => [...ORGANIZATION_KEYS.all, 'detail'] as const,
  detail: (id: number) => [...ORGANIZATION_KEYS.details(), id] as const,
  members: (id: number) => [...ORGANIZATION_KEYS.detail(id), 'members'] as const,
  invitations: (id: number) => [...ORGANIZATION_KEYS.detail(id), 'invitations'] as const,
  user: (userId: number | string) => [...ORGANIZATION_KEYS.all, 'user', userId] as const,
};

/**
 * Get list of organizations
 */
export const useGetOrganizations = (params?: OrganizationListParams) => {
  return useQuery({
    queryKey: ORGANIZATION_KEYS.list(params),
    queryFn: () => OrganizationService.getOrganizations(params),
  });
};

/**
 * Get single organization
 */
export const useGetOrganization = (organizationId: number, enabled: boolean = true) => {
  return useQuery({
    queryKey: ORGANIZATION_KEYS.detail(organizationId),
    queryFn: () => OrganizationService.getOrganization(organizationId),
    enabled: enabled && !!organizationId,
  });
};

/**
 * Get current user's organizations
 */
export const useGetUserOrganizations = () => {
  return useQuery<Organization[]>({
    queryKey: ORGANIZATION_KEYS.user('me'),
    queryFn: () => OrganizationService.getUserOrganizations(),
    retry: 1, // Only retry once on failure
    retryOnMount: false, // Don't retry on mount if it failed before
  });
};

/**
 * Get current user's pending join requests
 */
export const useGetUserPendingRequests = () => {
  return useQuery<OrganizationMember[]>({
    queryKey: [...ORGANIZATION_KEYS.user('me'), 'pending'],
    queryFn: () => OrganizationService.getUserPendingRequests(),
    retry: 1,
    retryOnMount: false,
  });
};

/**
 * Get organization members
 */
export const useGetOrganizationMembers = (organizationId: number, enabled: boolean = true) => {
  return useQuery({
    queryKey: ORGANIZATION_KEYS.members(organizationId),
    queryFn: () => OrganizationService.getOrganizationMembers(organizationId),
    enabled: enabled && !!organizationId,
  });
};

/**
 * Get pending invitations
 */
export const useGetPendingInvitations = (organizationId: number, enabled: boolean = true) => {
  return useQuery({
    queryKey: ORGANIZATION_KEYS.invitations(organizationId),
    queryFn: () => OrganizationService.getPendingInvitations(organizationId),
    enabled: enabled && !!organizationId,
  });
};

/**
 * Create organization mutation
 */
export const useCreateOrganization = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateOrganizationRequest) => OrganizationService.createOrganization(data),
    onSuccess: (organization) => {
      // Invalidate all organization-related queries to refresh data
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.all });
      // Specifically invalidate user organizations (for 'me' and any user ID)
      queryClient.invalidateQueries({ queryKey: [...ORGANIZATION_KEYS.all, 'user'] });
      // Invalidate the specific organization detail
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.detail(organization.id) });
    },
  });
};

/**
 * Update organization mutation
 */
export const useUpdateOrganization = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: UpdateOrganizationRequest }) =>
      OrganizationService.updateOrganization(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.detail(variables.id) });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.lists() });
    },
  });
};

/**
 * Join organization mutation
 */
export const useJoinOrganization = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: OrganizationJoinRequest) => OrganizationService.joinOrganization(data),
    onSuccess: (response) => {
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.detail(response.organization.id) });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.all });
    },
  });
};

/**
 * Leave organization mutation
 */
export const useLeaveOrganization = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: OrganizationLeaveRequest) => OrganizationService.leaveOrganization(data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.detail(variables.organization_id) });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.all });
    },
  });
};

/**
 * Accept or reject invitation mutation
 */
export const useAcceptOrRejectInvitation = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ organizationId, memberId, action }: {
      organizationId: number;
      memberId: number;
      action: 'accept' | 'reject'
    }) => OrganizationService.acceptOrRejectInvitation(organizationId, memberId, action),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.invitations(variables.organizationId) });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.members(variables.organizationId) });
    },
  });
};

/**
 * Invite member mutation
 */
export const useInviteMember = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ organizationId, data }: { organizationId: number; data: OrganizationInviteRequest }) =>
      OrganizationService.inviteMember(organizationId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.members(variables.organizationId) });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.invitations(variables.organizationId) });
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.detail(variables.organizationId) });
    },
  });
};

/**
 * Update member role mutation
 */
export const useUpdateMemberRole = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ organizationId, memberId, role }: {
      organizationId: number;
      memberId: number;
      role: 'admin' | 'member' | 'viewer'
    }) => OrganizationService.updateMemberRole(organizationId, memberId, role),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_KEYS.members(variables.organizationId) });
    },
  });
};

