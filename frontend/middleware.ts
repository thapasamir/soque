import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  
  // Get token from localStorage (we'll check this client-side)
  // Note: We can't access localStorage in middleware, so we'll do a simple path-based check
  // The real auth check happens in the AuthProvider
  
  // Define public routes that don't require authentication
  const publicRoutes = [
    '/',
    '/login',
    '/register',
    '/forgot-password',
    '/reset-password',
  ];
  
  // Define protected routes that require authentication
  const protectedRoutes = [
    '/dashboard',
    '/calendar',
    '/settings',
    '/profile',
    '/social-accounts',
  ];
  
  // Check if current path is a protected route
  const isProtectedRoute = protectedRoutes.some(route => 
    pathname.startsWith(route)
  );
  
  // Check if current path is a public route
  const isPublicRoute = publicRoutes.includes(pathname);
  
  // For protected routes, we'll let the AuthProvider handle the redirect
  // This middleware just adds headers for better UX
  if (isProtectedRoute) {
    // Add a header to indicate this is a protected route
    const response = NextResponse.next();
    response.headers.set('x-protected-route', 'true');
    return response;
  }
  
  // For public routes, continue normally
  return NextResponse.next();
}

export const config = {
  // Match all paths except static files and API routes
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     */
    '/((?!api|_next/static|_next/image|favicon.ico).*)',
  ],
};
