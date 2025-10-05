import apiClient, { tokenStorage } from '@/lib/api-client';
import { LoginRequest, RegisterRequest, AuthResponse, User } from '@/types/auth';
import { apiRequest } from '@/lib/api-error-handler';

/**
 * Unified Auth Service
 * Handles all authentication-related API calls
 */
export class AuthService {
  private static readonly BASE_PATH = '/users';

  /**
   * Login user
   */
  static async login(credentials: LoginRequest): Promise<AuthResponse> {
    const data = await apiRequest<{ access_token: string; user: User }>(
      () => apiClient.post(`${this.BASE_PATH}/login`, credentials),
      { successMessage: 'Login successful!', showSuccessToast: true }
    );
    
    // Store token
    tokenStorage.set(data.access_token);

    return { user: data.user, token: data.access_token };
  }

  /**
   * Register new user
   */
  static async register(data: RegisterRequest): Promise<AuthResponse> {
    const response = await apiRequest<{ access_token: string; user: User }>(
      () => apiClient.post(`${this.BASE_PATH}/register`, data),
      { successMessage: 'Account created successfully!', showSuccessToast: true }
    );

    // Store token
    tokenStorage.set(response.access_token);

    return { user: response.user, token: response.access_token };
  }

  /**
   * Get current user profile
   * Note: Errors are handled silently - returns null on failure instead of showing toast
   */
  static async getCurrentUser(): Promise<User | null> {
    try {
      const response = await apiClient.get<{ status: 'SUCCESS'; data: User; message: string }>(`${this.BASE_PATH}/me`);
      
      if (response.data.status === 'SUCCESS') {
        return response.data.data;
      }
      return null;
    } catch (error: any) {
      // Silently handle errors - don't show toast for current user fetch failures
      // The page will work fine without current user data
      console.error('Error fetching current user:', error);
      return null;
    }
  }

  /**
   * Logout user
   */
  static async logout(): Promise<void> {
    try {
      await apiClient.post(`${this.BASE_PATH}/logout`);
    } catch (error) {
      // Even if logout API fails, we still clear local token
      console.warn('Logout API call failed:', error);
    } finally {
      // Always clear local token
      tokenStorage.remove();
    }
  }

  /**
   * Check if user is authenticated
   */
  static isAuthenticated(): boolean {
    return !!tokenStorage.get();
  }

  /**
   * Refresh authentication token
   */
  static async refreshToken(): Promise<string> {
    const data = await apiRequest<{ access_token: string }>(
      () => apiClient.post(`${this.BASE_PATH}/refresh`),
      { errorMessage: 'Token refresh failed' }
    );

    tokenStorage.set(data.access_token);
    return data.access_token;
  }

  /**
   * Initiate password reset
   */
  static async forgotPassword(email: string): Promise<void> {
    await apiRequest<void>(
      () => apiClient.post(`${this.BASE_PATH}/forgot-password`, { email }),
      { successMessage: 'Password reset email sent', showSuccessToast: true }
    );
  }

  /**
   * Reset password with token
   */
  static async resetPassword(token: string, password: string): Promise<void> {
    await apiRequest<void>(
      () => apiClient.post(`${this.BASE_PATH}/reset-password`, { token, password }),
      { successMessage: 'Password reset successful', showSuccessToast: true }
    );
  }
}

export default AuthService;

