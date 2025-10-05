'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/providers/auth-provider';
import { toast } from 'sonner';

export function useProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth();
  const router = useRouter();
  
  useEffect(() => {
    // Wait for auth state to load
    if (isLoading) {
      return;
    }
    
    // If not authenticated, redirect to login
    if (!isAuthenticated) {
      toast.error('Please log in to access this page');
      router.push('/login');
      return;
    }
  }, [isAuthenticated, isLoading, router]);
  
  return {
    isAuthenticated,
    isLoading,
  };
}

// Higher-order component for protecting pages
export function withAuth<P extends object>(Component: React.ComponentType<P>) {
  return function AuthenticatedComponent(props: P) {
    const { isAuthenticated, isLoading } = useProtectedRoute();
    
    // Show loading while checking auth
    if (isLoading) {
      return (
        <div className="min-h-screen flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
        </div>
      );
    }
    
    // Don't render component if not authenticated (redirect happens in hook)
    if (!isAuthenticated) {
      return null;
    }
    
    return <Component {...props} />;
  };
}
