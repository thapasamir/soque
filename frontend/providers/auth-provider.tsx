'use client';

import { createContext, useContext, ReactNode, useState, useEffect, useCallback } from 'react';
import { AuthContextType, AuthState, User, LoginRequest, RegisterRequest } from '@/types/auth';
import { AuthService } from '@/services/auth/auth.service';
import { tokenStorage } from '@/lib/api-client';
import { toast } from 'sonner';

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [state, setState] = useState<AuthState>({
    user: null,
    token: null,
    isAuthenticated: false,
    isLoading: true,
  });

  // Initialize auth state on mount
  useEffect(() => {
    const initializeAuth = async () => {
      const token = tokenStorage.get();
      
      if (token) {
        // If token exists, set authenticated immediately to prevent redirect
        setState(prev => ({ ...prev, isAuthenticated: true, token, isLoading: false }));
        
        try {
          // Verify token is valid by fetching user profile
          const user = await AuthService.getCurrentUser();
          setState({
            user,
            token,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error) {
          // Token is invalid, clear it
          tokenStorage.remove();
          setState({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
          });
        }
      } else {
        setState(prev => ({ ...prev, isLoading: false }));
      }
    };

    initializeAuth();
  }, []);

  const login = useCallback(async (credentials: LoginRequest) => {
    try {
      setState(prev => ({ ...prev, isLoading: true }));
      
      const response = await AuthService.login(credentials);
      
      setState({
        user: response.user,
        token: response.token,
        isAuthenticated: true,
        isLoading: false,
      });
      
      // Toast message is handled in AuthService
    } catch (error: any) {
      setState(prev => ({ ...prev, isLoading: false }));
      
      // Toast message is handled in AuthService
      throw error;
    }
  }, []);

  const register = useCallback(async (data: RegisterRequest) => {
    try {
      setState(prev => ({ ...prev, isLoading: true }));
      
      const response = await AuthService.register(data);
      
      setState({
        user: response.user,
        token: response.token,
        isAuthenticated: true,
        isLoading: false,
      });
      
      // Toast message is handled in AuthService
    } catch (error: any) {
      setState(prev => ({ ...prev, isLoading: false }));
      
      // Toast message is handled in AuthService
      console.error('Registration error:', error);
      throw error;
    }
  }, []);

  const logout = useCallback(async () => {
    try {
      await AuthService.logout();
    } catch (error) {
      console.warn('Logout error:', error);
    } finally {
      setState({
        user: null,
        token: null,
        isAuthenticated: false,
        isLoading: false,
      });
      
      toast.success("You have been logged out.");
      
      // Redirect to home page
      if (typeof window !== 'undefined') {
        window.location.href = '/';
      }
    }
  }, []);

  const setUser = useCallback((user: User) => {
    setState(prev => ({ ...prev, user }));
  }, []);

  const value: AuthContextType = {
    ...state,
    login,
    register,
    logout,
    setUser,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}