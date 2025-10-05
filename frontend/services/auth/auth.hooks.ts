import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { LoginRequest, RegisterRequest, User } from '@/types/auth';
import { AuthService } from './auth.service';

// Query keys
const AUTH_KEYS = {
  currentUser: ['auth', 'current-user'] as const,
};

/**
 * Hook for user login
 */
export const useLogin = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (credentials: LoginRequest) => AuthService.login(credentials),
    onSuccess: (data) => {
      // Update current user query cache
      queryClient.setQueryData(AUTH_KEYS.currentUser, data.user);
      queryClient.invalidateQueries({ queryKey: AUTH_KEYS.currentUser });
    },
  });
};

/**
 * Hook for user registration
 */
export const useRegister = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: RegisterRequest) => AuthService.register(data),
    onSuccess: (data) => {
      // Update current user query cache
      queryClient.setQueryData(AUTH_KEYS.currentUser, data.user);
      queryClient.invalidateQueries({ queryKey: AUTH_KEYS.currentUser });
    },
  });
};

/**
 * Hook for user logout
 */
export const useLogout = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => AuthService.logout(),
    onSuccess: () => {
      // Clear all query cache
      queryClient.clear();

      // Redirect to home page
      if (typeof window !== 'undefined') {
        window.location.href = '/';
      }
    },
  });
};

/**
 * Hook to get current user
 */
export const useGetCurrentUser = () => {
  return useQuery<User | null>({
    queryKey: AUTH_KEYS.currentUser,
    queryFn: () => AuthService.getCurrentUser(),
    enabled: AuthService.isAuthenticated(),
    retry: false,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook for refreshing auth token
 */
export const useRefreshToken = () => {
  return useMutation({
    mutationFn: () => AuthService.refreshToken(),
  });
};

/**
 * Hook for forgot password
 */
export const useForgotPassword = () => {
  return useMutation({
    mutationFn: (email: string) => AuthService.forgotPassword(email),
  });
};

/**
 * Hook for reset password
 */
export const useResetPassword = () => {
  return useMutation({
    mutationFn: ({ token, password }: { token: string; password: string }) =>
      AuthService.resetPassword(token, password),
  });
};

