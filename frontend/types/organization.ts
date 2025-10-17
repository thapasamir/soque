/**
 * Organization Types
 */

export interface Organization {
  id: number;
  name: string;
  description?: string;
  email: string;
  is_active: boolean;
  is_blocked: boolean;
  created_at: string;
  updated_at?: string; // Optional since it can be None for newly created organizations
}

/**
 * Response from creating an organization - includes new access token
 */
export interface OrganizationCreateResponse {
  organization: Organization;
  access_token: string;
  token_type: string;
}

/**
 * Simplified organization for public listing (only id and name)
 */
export interface OrganizationSimple {
  id: number;
  name: string;
}

export interface OrganizationMemberUser {
  id: number;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  is_verified: boolean;
  phone_number?: string;
}

export interface OrganizationMember {
  id: number;
  organization_id: number;
  user_id: number;
  role: 'admin' | 'member' | 'viewer';
  status: 'pending' | 'accepted' | 'rejected';
  joined_at?: string;
  invited_at?: string;
  is_active: boolean;
  user?: OrganizationMemberUser;
}

export interface OrganizationListResponse {
  organizations: Organization[];
  pagination: {
    total: number;
    page: number;
    limit: number;
    total_pages: number;
  };
}

/**
 * Simplified organization list response for public endpoint (only id and name)
 */
export interface OrganizationSimpleListResponse {
  organizations: OrganizationSimple[];
  pagination: {
    total: number;
    page: number;
    limit: number;
    pages: number;
    has_next: boolean;
    has_prev: boolean;
  };
}

export interface CreateOrganizationRequest {
  name: string;
  description?: string;
  email: string;
}

export interface UpdateOrganizationRequest {
  name?: string;
  description?: string;
  email?: string;
}

export interface OrganizationJoinRequest {
  organization_id: number;
}

export interface OrganizationLeaveRequest {
  organization_id: number;
}

export interface OrganizationInvitationActionRequest {
  member_id: number;
  action: 'accept' | 'reject';
}

export interface OrganizationInvitationActionResponse {
  success: boolean;
  message: string;
  member: OrganizationMember;
}

export interface OrganizationJoinResponse {
  success: boolean;
  message: string;
  organization: Organization;
}

export interface OrganizationLeaveResponse {
  success: boolean;
  message: string;
}

export interface OrganizationListParams {
  search?: string;
  is_active?: boolean;
  is_blocked?: boolean;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
  page?: number;
  limit?: number;
}

export interface OrganizationInviteRequest {
  user_id: number;
  role: 'admin' | 'member' | 'viewer';
}

