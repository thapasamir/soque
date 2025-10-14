import apiClient from '@/lib/api-client';
import { apiRequest } from '@/lib/api-error-handler';
import {
  SocialAccount,
  SocialAccountSummary,
  SocialAccountUpdateRequest,
  OAuthInitiateRequest,
  OAuthInitiateResponse,
  OAuthCallbackRequest,
  OAuthCallbackResponse,
  FacebookPageListResponse,
  FacebookPageSyncResponse,
} from '@/types/social-account';

/**
 * Social Accounts Service
 * Handles all social account and OAuth-related API calls
 */
export class SocialAccountsService {
  private static readonly BASE_PATH = '/social-accounts';
  private static readonly FB_PAGES_PATH = '/facebook-pages';

  /**
   * Get all user's social accounts
   */
  static async getUserAccounts(): Promise<SocialAccount[]> {
    return apiRequest<SocialAccount[]>(
      () => apiClient.get(`${this.BASE_PATH}/`)
    );
  }

  /**
   * Get user's social accounts summary
   */
  static async getUserSummary(): Promise<SocialAccountSummary> {
    return apiRequest<SocialAccountSummary>(
      () => apiClient.get(`${this.BASE_PATH}/summary`)
    );
  }

  /**
   * Get specific social account by ID
   */
  static async getAccountById(accountId: number): Promise<SocialAccount> {
    return apiRequest<SocialAccount>(
      () => apiClient.get(`${this.BASE_PATH}/${accountId}`)
    );
  }

  /**
   * Update social account settings
   */
  static async updateAccount(
    accountId: number,
    updateData: SocialAccountUpdateRequest
  ): Promise<SocialAccount> {
    return apiRequest<SocialAccount>(
      () => apiClient.patch(`${this.BASE_PATH}/${accountId}`, updateData),
      { successMessage: 'Account updated successfully', showSuccessToast: true }
    );
  }

  /**
   * Disconnect social account
   */
  static async disconnectAccount(accountId: number): Promise<void> {
    return apiRequest<void>(
      () => apiClient.delete(`${this.BASE_PATH}/${accountId}`),
      { successMessage: 'Account disconnected successfully', showSuccessToast: true }
    );
  }

  /**
   * Refresh account token
   */
  static async refreshAccountToken(accountId: number): Promise<SocialAccount> {
    return apiRequest<SocialAccount>(
      () => apiClient.post(`${this.BASE_PATH}/${accountId}/refresh-token`),
      { successMessage: 'Token refreshed successfully', showSuccessToast: true }
    );
  }

  /**
   * Initiate OAuth flow
   */
  static async initiateOAuth(request: OAuthInitiateRequest): Promise<OAuthInitiateResponse> {
    return apiRequest<OAuthInitiateResponse>(
      () => apiClient.post(`${this.BASE_PATH}/oauth/initiate`, request)
    );
  }

  /**
   * Handle OAuth callback
   */
  static async handleOAuthCallback(request: OAuthCallbackRequest): Promise<OAuthCallbackResponse> {
    const result = await apiRequest<OAuthCallbackResponse>(
      () => apiClient.post(`${this.BASE_PATH}/oauth/callback`, request)
    );

    // Show appropriate toast based on success
    if (result.success) {
      // Toast already shown in apiRequest
    }

    return result;
  }

  /**
   * Get all user's Facebook pages
   */
  static async getUserFacebookPages(): Promise<FacebookPageListResponse> {
    return apiRequest<FacebookPageListResponse>(
      () => apiClient.get(this.FB_PAGES_PATH)
    );
  }

  /**
   * Get Facebook pages by social account ID
   */
  static async getPagesByAccount(socialAccountId: number): Promise<FacebookPageListResponse> {
    return apiRequest<FacebookPageListResponse>(
      () => apiClient.get(`${this.FB_PAGES_PATH}/social-account/${socialAccountId}`)
    );
  }

  /**
   * Sync Facebook pages from account
   */
  static async syncFacebookPages(socialAccountId: number): Promise<FacebookPageSyncResponse> {
    return apiRequest<FacebookPageSyncResponse>(
      () => apiClient.post(`${this.FB_PAGES_PATH}/sync/${socialAccountId}`),
      { successMessage: 'Facebook pages synced successfully', showSuccessToast: true }
    );
  }
}

export default SocialAccountsService;

