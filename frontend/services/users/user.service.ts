import apiClient from '@/lib/api-client';
import { apiRequest } from '@/lib/api-error-handler';
import { User } from '@/types/auth';
import { UserSearchParams, UserSearchResult } from '@/types/user';
import { MESSAGES } from '@/constants/messages';

/**
 * User Service
 * Handles all user-related API calls
 */
export class UserService {
    private static readonly BASE_PATH = '/users';

    /**
     * Search for users by email or username
     */
    static async searchByEmail(params: UserSearchParams): Promise<UserSearchResult> {
        const response = await apiRequest<{ status: string; data: UserSearchResult }>(
            () => apiClient.get(`${this.BASE_PATH}/`, { params }),
            {
                errorMessage: MESSAGES.ERROR.USER_NOT_FOUND,
            }
        );

        // Handle both response formats
        if (response.status === 'SUCCESS' && response.data) {
            return response.data;
        } else if ('users' in response) {
            return response as unknown as UserSearchResult;
        }

        return { users: [], total: 0 };
    }

    /**
     * Get user by ID
     */
    static async getUserById(userId: number): Promise<User | null> {
        try {
            const response = await apiClient.get<{ status: 'SUCCESS'; data: User }>(`${this.BASE_PATH}/${userId}`);

            if (response.data.status === 'SUCCESS') {
                return response.data.data;
            }
            return null;
        } catch (error) {
            console.error('Error fetching user:', error);
            return null;
        }
    }

    /**
     * Get all users (admin only)
     */
    static async getAllUsers(params?: { limit?: number; offset?: number }): Promise<UserSearchResult> {
        const response = await apiRequest<{ status: 'SUCCESS'; data: UserSearchResult }>(
            () => apiClient.get(`${this.BASE_PATH}/`, { params }),
            { errorMessage: MESSAGES.ERROR.GENERIC }
        );

        if (response.status === 'SUCCESS') {
            return response.data;
        }

        return { users: [], total: 0 };
    }
}

export default UserService;
