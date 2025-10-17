import apiClient, { tokenStorage } from '@/lib/api-client';
import { apiRequest } from '@/lib/api-error-handler';
import { toast } from 'sonner';
import {
  Organization,
  OrganizationMember,
  OrganizationListResponse,
  OrganizationSimpleListResponse,
  CreateOrganizationRequest,
  UpdateOrganizationRequest,
  OrganizationJoinRequest,
  OrganizationLeaveRequest,
  OrganizationInvitationActionRequest,
  OrganizationInvitationActionResponse,
  OrganizationJoinResponse,
  OrganizationLeaveResponse,
  OrganizationListParams,
  OrganizationCreateResponse,
  OrganizationInviteRequest,
} from '@/types/organization';

/**
 * Organization Service
 * Handles all organization-related API calls
 */
export class OrganizationService {
  private static readonly BASE_PATH = '/organizations';

  /**
   * Get list of organizations with filters (public endpoint - returns only id and name)
   * Note: This endpoint returns data directly (not wrapped in status/data format)
   */
  static async getOrganizations(params?: OrganizationListParams): Promise<OrganizationSimpleListResponse> {
    try {
      const response = await apiClient.get<OrganizationSimpleListResponse>(this.BASE_PATH, { params });
      // Public endpoint returns data directly, not wrapped
      return response.data;
    } catch (error) {
      // Handle errors manually since we're not using apiRequest
      if (error instanceof Error) {
        throw error;
      }
      throw new Error('Failed to fetch organizations');
    }
  }

  /**
   * Get single organization by ID
   * Note: This endpoint returns data directly (not wrapped in status/data format)
   */
  static async getOrganization(organizationId: number): Promise<Organization> {
    try {
      const response = await apiClient.get<Organization>(`${this.BASE_PATH}/${organizationId}`);
      // Endpoint returns data directly, not wrapped
      return response.data;
    } catch (error) {
      // Handle errors manually since we're not using apiRequest
      if (error instanceof Error) {
        throw error;
      }
      throw new Error('Failed to fetch organization');
    }
  }

  /**
   * Create new organization
   * Returns organization and new access token with org_id
   */
  static async createOrganization(data: CreateOrganizationRequest): Promise<Organization> {
    try {
      const response = await apiClient.post<OrganizationCreateResponse>(this.BASE_PATH, data);
      const result = response.data;
      
      // Update token in storage with new token that includes org_id
      if (result.access_token) {
        tokenStorage.set(result.access_token);
      }
      
      toast.success('Organization created successfully');
      return result.organization;
    } catch (error) {
      // Handle errors manually since we're not using apiRequest
      if (error instanceof Error) {
        throw error;
      }
      throw new Error('Failed to create organization');
    }
  }

  /**
   * Update organization
   */
  static async updateOrganization(
    organizationId: number,
    data: UpdateOrganizationRequest
  ): Promise<Organization> {
    return apiRequest<Organization>(
      () => apiClient.put(`${this.BASE_PATH}/${organizationId}`, data),
      { successMessage: 'Organization updated successfully', showSuccessToast: true }
    );
  }

  /**
   * Get current user's organizations
   * Note: This endpoint returns data directly (not wrapped in status/data format)
   */
  static async getUserOrganizations(): Promise<Organization[]> {
    try {
      const response = await apiClient.get<Organization[]>(`${this.BASE_PATH}/user/me`);
      // Endpoint returns data directly, not wrapped
      return response.data || [];
    } catch (error: any) {
      // Silently return empty array for any error - don't throw
      // This allows the UI to show appropriate state (no organizations)
      console.error('Error fetching user organizations:', error);
      return [];
    }
  }

  /**
   * Get current user's pending join requests
   * Note: This endpoint returns data directly (not wrapped in status/data format)
   */
  static async getUserPendingRequests(): Promise<OrganizationMember[]> {
    try {
      const response = await apiClient.get<OrganizationMember[]>(`${this.BASE_PATH}/user/me/pending`);
      // Endpoint returns data directly, not wrapped
      return response.data || [];
    } catch (error: any) {
      // Silently return empty array for any error - don't throw
      // This allows the UI to show appropriate state (no pending requests)
      console.error('Error fetching pending requests:', error);
      return [];
    }
  }

  /**
   * Join an organization
   */
  static async joinOrganization(data: OrganizationJoinRequest): Promise<OrganizationJoinResponse> {
    return apiRequest<OrganizationJoinResponse>(
      () => apiClient.post(`${this.BASE_PATH}/join`, data),
      { successMessage: 'Organization join request sent', showSuccessToast: true }
    );
  }

  /**
   * Leave an organization
   */
  static async leaveOrganization(data: OrganizationLeaveRequest): Promise<OrganizationLeaveResponse> {
    return apiRequest<OrganizationLeaveResponse>(
      () => apiClient.post(`${this.BASE_PATH}/leave`, data),
      { successMessage: 'Left organization successfully', showSuccessToast: true }
    );
  }

  /**
   * Get organization members
   * Note: This endpoint returns data directly (not wrapped in status/data format)
   */
  static async getOrganizationMembers(organizationId: number): Promise<OrganizationMember[]> {
    try {
      const response = await apiClient.get<OrganizationMember[]>(`${this.BASE_PATH}/${organizationId}/members`);
      // Endpoint returns data directly, not wrapped
      return response.data || [];
    } catch (error: any) {
      // Silently return empty array for any error
      console.error('Error fetching organization members:', error);
      return [];
    }
  }

  /**
   * Get pending invitations for an organization (admin only)
   * Note: This endpoint returns data directly (not wrapped in status/data format)
   */
  static async getPendingInvitations(organizationId: number): Promise<OrganizationMember[]> {
    try {
      const response = await apiClient.get<OrganizationMember[]>(`${this.BASE_PATH}/${organizationId}/invitations/pending`);
      // Endpoint returns data directly, not wrapped
      return response.data || [];
    } catch (error: any) {
      // Silently return empty array for any error
      console.error('Error fetching pending invitations:', error);
      return [];
    }
  }

  /**
   * Accept or reject an invitation (admin only)
   */
  static async acceptOrRejectInvitation(
    organizationId: number,
    memberId: number,
    action: 'accept' | 'reject'
  ): Promise<OrganizationInvitationActionResponse> {
    return apiRequest<OrganizationInvitationActionResponse>(
      () => apiClient.post(
        `${this.BASE_PATH}/${organizationId}/invitations/${memberId}/action`,
        { action }
      ),
      { 
        successMessage: `Invitation ${action}ed successfully`, 
        showSuccessToast: true 
      }
    );
  }

  /**
   * Invite a user to join an organization (admin only)
   * Note: This endpoint returns data directly (not wrapped in status/data format)
   */
  static async inviteMember(
    organizationId: number,
    data: OrganizationInviteRequest
  ): Promise<OrganizationMember> {
    try {
      const response = await apiClient.post<OrganizationMember>(
        `${this.BASE_PATH}/${organizationId}/members/invite`,
        data
      );
      // Endpoint returns data directly, not wrapped
      toast.success('Member invited successfully');
      return response.data;
    } catch (error: any) {
      // Handle errors manually
      if (error.response?.data?.message) {
        toast.error(error.response.data.message);
      } else {
        toast.error('Failed to invite member');
      }
      throw error;
    }
  }

  /**
   * Update organization member role (admin only)
   */
  static async updateMemberRole(
    organizationId: number,
    memberId: number,
    role: 'admin' | 'member' | 'viewer'
  ): Promise<OrganizationMember> {
    return apiRequest<OrganizationMember>(
      () => apiClient.put(
        `${this.BASE_PATH}/${organizationId}/members/${memberId}/role`,
        { role }
      ),
      { 
        successMessage: 'Member role updated successfully', 
        showSuccessToast: true 
      }
    );
  }
}

