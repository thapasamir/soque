import { useMutation, useQuery, UseQueryResult } from '@tanstack/react-query';
import { UserService } from './user.service';
import { UserSearchParams, UserSearchResult } from '@/types/user';
import { User } from '@/types/auth';

/**
 * Hook to search for users by email
 */
export function useSearchUserByEmail(params: UserSearchParams, enabled = true): UseQueryResult<UserSearchResult> {
    return useQuery({
        queryKey: ['users', 'search', params.query],
        queryFn: () => UserService.searchByEmail(params),
        enabled: enabled && !!params.query,
        staleTime: 30000, // 30 seconds
    });
}

/**
 * Hook to get user by ID
 */
export function useGetUserById(userId: number | null): UseQueryResult<User | null> {
    return useQuery({
        queryKey: ['users', userId],
        queryFn: () => userId ? UserService.getUserById(userId) : Promise.resolve(null),
        enabled: !!userId,
        staleTime: 5 * 60 * 1000, // 5 minutes
    });
}
