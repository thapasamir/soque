# Frontend Coding Guidelines

> **Purpose**: Establish consistent patterns and best practices for the Soque frontend codebase to ensure maintainability, scalability, and code quality.

## Table of Contents
1. [Component Structure](#component-structure)
2. [Service Layer Pattern](#service-layer-pattern)
3. [Type Safety](#type-safety)
4. [Error Handling](#error-handling)
5. [File Organization](#file-organization)
6. [Constants & Configuration](#constants--configuration)
7. [React Query Patterns](#react-query-patterns)
8. [Styling & UI](#styling--ui)
9. [Performance](#performance)
10. [Testing](#testing)
11. [Code Quality Rules](#code-quality-rules)

---

## Component Structure

### Component Size & Complexity
- **Target: 100-200 lines** per component
- **Maximum: 300 lines** - if exceeded, refactor
- **Maximum: 10 props** - use composition or context for more
- **Maximum: 5 useState hooks** - extract to custom hook if more needed

### Component Organization Pattern
```tsx
// 1. Imports (grouped and ordered)
import { useState, useEffect, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui';
import { useGetData } from '@/services';
import { MyType } from '@/types';
import { CONSTANTS } from '@/constants';

// 2. Types/Interfaces (component-specific only)
interface MyComponentProps {
  id: number;
  onSuccess?: () => void;
}

// 3. Component definition
export function MyComponent({ id, onSuccess }: MyComponentProps) {
  // 3a. Hooks (router → state → queries → mutations → custom)
  const router = useRouter();
  const [isOpen, setIsOpen] = useState(false);
  const { data, isLoading } = useGetData(id);
  const mutation = useMutateData();
  const customHook = useMyCustomHook();

  // 3b. Derived state & memoized values
  const isValid = useMemo(() => data?.status === 'active', [data]);

  // 3c. Event handlers (grouped by purpose)
  const handleSubmit = async () => { /* ... */ };
  const handleCancel = () => { /* ... */ };

  // 3d. Effects (with clear dependencies)
  useEffect(() => {
    // Effect logic
  }, [dependency]);

  // 3e. Early returns (loading, error, empty states)
  if (isLoading) return <LoadingSkeleton />;
  if (!data) return <EmptyState />;

  // 3f. Main render
  return <div>{/* JSX */}</div>;
}
```

### When to Extract Components
Extract when any of these apply:
- Section exceeds **50 lines**
- Logic is **reused** in 2+ places
- Component has **complex state** management
- **Testing** would be easier in isolation
- Improves **readability** significantly

**Examples:**
```tsx
// ❌ Bad: 150-line modal inline
<div className="modal">
  {/* 150 lines of complex modal code */}
</div>

// ✅ Good: Extracted component
<AddMemberDialog 
  isOpen={isOpen} 
  onClose={handleClose}
  onSuccess={refetch}
/>
```

### Component Naming
- **PascalCase** for components: `UserProfile.tsx`
- **Descriptive names**: `AddMemberDialog` not `Dialog`
- **Suffix patterns**: `*Dialog`, `*Modal`, `*Form`, `*List`, `*Item`

---

## Service Layer Pattern

### Golden Rule: Never Call API Client Directly in Components

**❌ Bad:**
```tsx
// Component making direct API call
const response = await apiClient.get('/users/', { 
  params: { query: email } 
});
```

**✅ Good:**
```tsx
// Service layer
export class UserService {
  static async searchByEmail(params: UserSearchParams) {
    return await apiRequest(
      () => apiClient.get('/users/', { params }),
      { errorMessage: MESSAGES.ERROR.USER_NOT_FOUND }
    );
  }
}

// Component using service
const result = await UserService.searchByEmail({ query: email });
```

### Service Class Structure
```typescript
import apiClient from '@/lib/api-client';
import { apiRequest } from '@/lib/api-error-handler';
import { MESSAGES } from '@/constants/messages';

/**
 * Service for managing [resource] operations
 */
export class MyResourceService {
  private static readonly BASE_PATH = '/my-resource';

  /**
   * Get resource by ID
   */
  static async getById(id: number): Promise<MyResource> {
    return await apiRequest(
      () => apiClient.get(`${this.BASE_PATH}/${id}`),
      { errorMessage: MESSAGES.ERROR.NOT_FOUND }
    );
  }

  /**
   * Create new resource
   */
  static async create(data: CreateRequest): Promise<MyResource> {
    return await apiRequest(
      () => apiClient.post(this.BASE_PATH, data),
      { 
        successMessage: MESSAGES.SUCCESS.CREATED,
        showSuccessToast: true 
      }
    );
  }

  /**
   * Update existing resource
   */
  static async update(id: number, data: UpdateRequest): Promise<MyResource> {
    return await apiRequest(
      () => apiClient.put(`${this.BASE_PATH}/${id}`, data),
      { successMessage: MESSAGES.SUCCESS.UPDATED }
    );
  }

  /**
   * Delete resource
   */
  static async delete(id: number): Promise<void> {
    return await apiRequest(
      () => apiClient.delete(`${this.BASE_PATH}/${id}`),
      { successMessage: MESSAGES.SUCCESS.DELETED }
    );
  }
}
```

### React Query Hooks (Always Wrap Services)
```typescript
// services/my-resource/my-resource.hooks.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { MyResourceService } from './my-resource.service';
import { STALE_TIME } from '@/constants/timeouts';

export function useGetMyResource(id: number) {
  return useQuery({
    queryKey: ['my-resource', id],
    queryFn: () => MyResourceService.getById(id),
    staleTime: STALE_TIME.MEDIUM,
    enabled: !!id, // Only fetch if ID exists
  });
}

export function useCreateMyResource() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: MyResourceService.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['my-resource'] });
    },
  });
}
```

---

## Type Safety

### Zero Tolerance for `any`
**❌ Never:**
```typescript
const [data, setData] = useState<any>(null);
const result: any = await fetchData();
function handleClick(event: any) { }
```

**✅ Always:**
```typescript
const [data, setData] = useState<MyData | null>(null);
const result: MyResult = await fetchData();
function handleClick(event: React.MouseEvent<HTMLButtonElement>) { }
```

### Define Comprehensive Types
```typescript
// types/my-resource.ts

/** Main resource entity */
export interface MyResource {
  id: number;
  name: string;
  status: ResourceStatus;
  createdAt: string;
  updatedAt?: string;
}

/** Enum for resource status */
export enum ResourceStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  PENDING = 'pending',
}

/** Request payload for creating resource */
export interface CreateMyResourceRequest {
  name: string;
  description?: string;
}

/** Request payload for updating resource */
export interface UpdateMyResourceRequest {
  name?: string;
  status?: ResourceStatus;
}

/** Search/filter parameters */
export interface MyResourceSearchParams {
  query?: string;
  status?: ResourceStatus;
  limit?: number;
  offset?: number;
}

/** API response wrapper */
export interface MyResourceListResponse {
  items: MyResource[];
  total: number;
  hasMore: boolean;
}
```

### Use Type Guards
```typescript
function isValidUser(user: unknown): user is User {
  return (
    typeof user === 'object' &&
    user !== null &&
    'id' in user &&
    'email' in user &&
    typeof (user as User).id === 'number'
  );
}

// Usage
if (isValidUser(data)) {
  // TypeScript knows data is User here
  console.log(data.email);
}
```

---

## Error Handling

### Use Centralized Error Handler
**Always use `apiRequest` wrapper:**
```typescript
const data = await apiRequest(
  () => apiClient.post('/endpoint', payload),
  {
    successMessage: MESSAGES.SUCCESS.CREATED,
    errorMessage: MESSAGES.ERROR.GENERIC,
    showSuccessToast: true,
  }
);
```

### Component Error Handling
```typescript
try {
  await mutation.mutateAsync(data);
  // Success toast shown automatically by service
} catch (error) {
  // Error toast shown automatically
  // Only add custom logic if needed
  console.error('Additional context:', error);
}
```

### Silent Error Handling (When Appropriate)
```typescript
// For non-critical operations
static async getCurrentUser(): Promise<User | null> {
  try {
    const response = await apiClient.get('/users/me');
    return response.data;
  } catch (error) {
    // Page works without user data - fail silently
    console.error('Failed to fetch user:', error);
    return null;
  }
}
```

### Error Boundaries for React Errors
```tsx
// Use error boundaries for component errors
<ErrorBoundary fallback={<ErrorFallback />}>
  <MyComponent />
</ErrorBoundary>
```

---

## File Organization

### Directory Structure
```
frontend/
├── app/                    # Next.js pages (App Router)
│   ├── (auth)/            # Route groups
│   │   ├── login/
│   │   └── register/
│   ├── dashboard/
│   └── posts/
│       ├── [id]/
│       └── create/
├── components/            # Reusable components
│   ├── ui/               # shadcn/ui base components
│   ├── common/           # Shared app components
│   │   ├── Header.tsx
│   │   ├── Footer.tsx
│   │   └── LoadingSkeleton.tsx
│   └── [feature]/        # Feature-specific components
│       ├── AddDialog.tsx
│       ├── ListItem.tsx
│       └── index.ts
├── services/             # API services & hooks
│   ├── auth/
│   │   ├── auth.service.ts
│   │   ├── auth.hooks.ts
│   │   └── index.ts
│   └── users/
├── types/                # TypeScript definitions
│   ├── auth.ts
│   ├── user.ts
│   └── common.ts
├── lib/                  # Utilities & helpers
│   ├── api-client.ts
│   ├── api-error-handler.ts
│   └── utils.ts
├── hooks/                # Custom React hooks
│   ├── use-auth.ts
│   └── use-debounce.ts
├── constants/            # Constants & config
│   ├── timeouts.ts
│   ├── messages.ts
│   └── routes.ts
└── providers/            # Context providers
    ├── auth-provider.tsx
    └── theme-provider.tsx
```

### Naming Conventions
| Type | Convention | Example |
|------|-----------|---------|
| Components | PascalCase | `UserProfile.tsx` |
| Hooks | camelCase + `use` prefix | `useAuth.ts` |
| Services | PascalCase + `Service` suffix | `AuthService` |
| Types/Interfaces | PascalCase | `User`, `LoginRequest` |
| Constants | UPPER_SNAKE_CASE | `API_BASE_URL` |
| Utilities | kebab-case | `api-client.ts` |
| Folders | kebab-case | `user-roles/` |

### Barrel Exports (index.ts)
```typescript
// components/user-roles/index.ts
export { AddMemberDialog } from './AddMemberDialog';
export { MemberListItem } from './MemberListItem';
export { InvitationListItem } from './InvitationListItem';

// Usage elsewhere
import { AddMemberDialog, MemberListItem } from '@/components/user-roles';
```

---

## Constants & Configuration

### Always Use Centralized Constants
**❌ Bad:**
```typescript
setTimeout(() => router.push('/home'), 2000); // Magic number
toast.success('User created successfully');   // Hardcoded
const API_URL = 'http://localhost:8000';      // Inline config
```

**✅ Good:**
```typescript
import { TIMEOUTS } from '@/constants/timeouts';
import { MESSAGES } from '@/constants/messages';
import { API_CONFIG } from '@/lib/constants';

setTimeout(() => router.push('/home'), TIMEOUTS.OAUTH_REDIRECT_DELAY);
toast.success(MESSAGES.SUCCESS.USER_CREATED);
const apiUrl = API_CONFIG.baseUrl;
```

### Constants File Structure
```typescript
// constants/timeouts.ts
export const TIMEOUTS = {
  OAUTH_REDIRECT_DELAY: 2000,
  API_REQUEST_TIMEOUT: 30000,
  SEARCH_DEBOUNCE: 300,
  TOAST_DURATION: 3000,
} as const;

export const STALE_TIME = {
  SHORT: 1 * 60 * 1000,      // 1 minute
  MEDIUM: 5 * 60 * 1000,     // 5 minutes
  LONG: 15 * 60 * 1000,      // 15 minutes
  VERY_LONG: 60 * 60 * 1000, // 1 hour
} as const;

// constants/messages.ts
export const MESSAGES = {
  SUCCESS: {
    CREATED: 'Created successfully',
    UPDATED: 'Updated successfully',
    DELETED: 'Deleted successfully',
  },
  ERROR: {
    GENERIC: 'Something went wrong',
    NETWORK: 'Network error occurred',
    NOT_FOUND: 'Resource not found',
  },
} as const;

// constants/routes.ts
export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  DASHBOARD: '/dashboard',
  POSTS: {
    LIST: '/posts',
    CREATE: '/posts/create',
    EDIT: (id: number) => `/posts/${id}/edit`,
  },
} as const;
```

---

## React Query Patterns

### Query Keys (Hierarchical Structure)
```typescript
// ✅ Good - Hierarchical and consistent
['users']                          // All users
['users', userId]                  // Specific user
['users', 'search', query]         // User search
['posts']                          // All posts
['posts', { status: 'draft' }]     // Filtered posts
['posts', postId]                  // Specific post
['posts', postId, 'comments']      // Post's comments
```

### Stale Time Configuration
```typescript
import { STALE_TIME } from '@/constants/timeouts';

// Frequently changing data
useQuery({
  queryKey: ['notifications'],
  queryFn: getNotifications,
  staleTime: STALE_TIME.SHORT, // 1 minute
});

// Moderately changing data
useQuery({
  queryKey: ['users', userId],
  queryFn: () => getUser(userId),
  staleTime: STALE_TIME.MEDIUM, // 5 minutes
});

// Rarely changing data
useQuery({
  queryKey: ['organizations'],
  queryFn: getOrganizations,
  staleTime: STALE_TIME.LONG, // 15 minutes
});
```

### Mutation with Optimistic Updates
```typescript
const mutation = useMutation({
  mutationFn: updateUser,
  onMutate: async (newData) => {
    // Cancel outgoing refetches
    await queryClient.cancelQueries({ queryKey: ['users', userId] });
    
    // Snapshot previous value
    const previousUser = queryClient.getQueryData(['users', userId]);
    
    // Optimistically update
    queryClient.setQueryData(['users', userId], newData);
    
    return { previousUser };
  },
  onError: (err, newData, context) => {
    // Rollback on error
    queryClient.setQueryData(['users', userId], context?.previousUser);
  },
  onSettled: () => {
    // Refetch after mutation
    queryClient.invalidateQueries({ queryKey: ['users', userId] });
  },
});
```

---

## Styling & UI

### Use Tailwind CSS Consistently
```tsx
// ✅ Good - Tailwind utility classes
<div className="flex items-center gap-4 p-6 bg-white dark:bg-gray-900 rounded-lg shadow-md">
  <Button className="bg-orange-500 hover:bg-orange-600 text-white">
    Submit
  </Button>
</div>

// ❌ Avoid inline styles
<div style={{ display: 'flex', padding: '24px' }}>
```

### shadcn/ui Component Usage
```tsx
// Use shadcn/ui components for consistency
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader } from '@/components/ui/dialog';
```

### Responsive Design
```tsx
// Mobile-first approach
<div className="
  grid 
  grid-cols-1          // Mobile: 1 column
  md:grid-cols-2       // Tablet: 2 columns
  lg:grid-cols-3       // Desktop: 3 columns
  gap-4
">
```

### Dark Mode Support
```tsx
// Always include dark mode variants
<div className="bg-white dark:bg-gray-900 text-gray-900 dark:text-white">
  <p className="text-gray-600 dark:text-gray-400">Description</p>
</div>
```

---

## Performance

### Code Splitting
```tsx
// Lazy load heavy components
const HeavyChart = lazy(() => import('@/components/HeavyChart'));

function Dashboard() {
  return (
    <Suspense fallback={<LoadingSkeleton />}>
      <HeavyChart data={data} />
    </Suspense>
  );
}
```

### Memoization
```tsx
// Memoize expensive calculations
const expensiveValue = useMemo(() => {
  return computeExpensiveValue(data);
}, [data]);

// Memoize callback functions
const handleClick = useCallback(() => {
  doSomething(id);
}, [id]);

// Memoize components
const MemoizedComponent = memo(MyComponent);
```

### Image Optimization
```tsx
// ✅ Use Next.js Image component
import Image from 'next/image';

<Image
  src="/profile.jpg"
  alt="User profile"
  width={200}
  height={200}
  priority // For above-the-fold images
/>

// ❌ Avoid raw img tags
<img src="/profile.jpg" alt="User profile" />
```

### Debouncing & Throttling
```tsx
// Debounce search inputs
const debouncedSearch = useDebouncedValue(searchQuery, TIMEOUTS.SEARCH_DEBOUNCE);

useEffect(() => {
  if (debouncedSearch) {
    performSearch(debouncedSearch);
  }
}, [debouncedSearch]);
```

---

## Testing

### Unit Tests for Services
```typescript
// services/__tests__/user.service.test.ts
import { UserService } from '../user.service';
import apiClient from '@/lib/api-client';

jest.mock('@/lib/api-client');

describe('UserService', () => {
  it('should search users by email', async () => {
    const mockUsers = [{ id: 1, email: 'test@example.com' }];
    (apiClient.get as jest.Mock).mockResolvedValue({
      data: { users: mockUsers }
    });

    const result = await UserService.searchByEmail({ query: 'test' });
    
    expect(result.users).toEqual(mockUsers);
    expect(apiClient.get).toHaveBeenCalledWith('/users/', {
      params: { query: 'test' }
    });
  });
});
```

### Component Tests
```tsx
// components/__tests__/Button.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from '../Button';

describe('Button', () => {
  it('should call onClick when clicked', () => {
    const handleClick = jest.fn();
    render(<Button onClick={handleClick}>Click me</Button>);
    
    fireEvent.click(screen.getByText('Click me'));
    
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
});
```

### Integration Tests
```tsx
// __tests__/user-flow.test.tsx
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

describe('User Management Flow', () => {
  it('should add a new member', async () => {
    const queryClient = new QueryClient();
    render(
      <QueryClientProvider client={queryClient}>
        <UsersPage />
      </QueryClientProvider>
    );

    // Open dialog
    await userEvent.click(screen.getByText('Add Member'));
    
    // Fill form
    await userEvent.type(screen.getByPlaceholderText('Email'), 'new@example.com');
    await userEvent.click(screen.getByText('Search'));
    
    // Verify member added
    await waitFor(() => {
      expect(screen.getByText('new@example.com')).toBeInTheDocument();
    });
  });
});
```

---

## Code Quality Rules

### Complexity Limits
| Metric | Limit | Action if Exceeded |
|--------|-------|-------------------|
| Lines per file | 300 | Extract components/functions |
| Props per component | 10 | Use composition or context |
| useState per component | 5 | Extract to custom hook |
| Function parameters | 4 | Use object parameters |
| Lines per function | 50 | Break into smaller functions |
| Cyclomatic complexity | 10 | Simplify logic |

### Import Organization
```typescript
// 1. React & Next.js
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Image from 'next/image';

// 2. Third-party libraries
import { toast } from 'sonner';
import { formatDistanceToNow } from 'date-fns';

// 3. Internal absolute imports (grouped by type)
import { Button } from '@/components/ui/button';
import { useAuth } from '@/services/auth';
import { User } from '@/types/auth';
import { MESSAGES } from '@/constants/messages';

// 4. Relative imports (avoid when possible)
import { helper } from './utils';
```

### Comments & Documentation
```typescript
/**
 * Search for users by email address
 * 
 * @param params - Search parameters including query and limit
 * @returns Promise resolving to search results with users array
 * @throws {Error} If API request fails
 * 
 * @example
 * const result = await UserService.searchByEmail({ 
 *   query: 'john@example.com',
 *   limit: 10 
 * });
 */
static async searchByEmail(params: UserSearchParams): Promise<UserSearchResult> {
  // Implementation
}

// Inline comments explain WHY, not WHAT
// Use silent error handling since component shows "not found" UI
return await apiRequest(/* ... */);
```

### Code Formatting
- Use **Prettier** for consistent formatting
- **2 spaces** for indentation
- **Single quotes** for strings
- **Trailing commas** in multi-line structures
- **Semicolons** required

---

## Common Patterns

### Loading States
```tsx
const { data, isLoading, error } = useGetData(id);

if (isLoading) return <PageLoadingSkeleton />;
if (error) return <ErrorDisplay error={error} />;
if (!data) return <EmptyState message="No data found" />;

return <Content data={data} />;
```

### Form Handling
```tsx
const [formData, setFormData] = useState<FormData>({
  name: '',
  email: '',
});

const handleChange = (field: keyof FormData, value: string) => {
  setFormData(prev => ({ ...prev, [field]: value }));
};

const handleSubmit = async (e: React.FormEvent) => {
  e.preventDefault();
  await mutation.mutateAsync(formData);
};
```

### Modal/Dialog Pattern
```tsx
const [isOpen, setIsOpen] = useState(false);

return (
  <>
    <Button onClick={() => setIsOpen(true)}>Open Dialog</Button>
    
    <MyDialog 
      isOpen={isOpen} 
      onClose={() => setIsOpen(false)}
      onSuccess={() => {
        setIsOpen(false);
        refetch();
      }}
    />
  </>
);
```

### Conditional Rendering
```tsx
// ✅ Good - Clear and readable
{isAdmin && <AdminPanel />}
{user ? <UserProfile user={user} /> : <LoginPrompt />}
{items.length > 0 ? (
  <ItemList items={items} />
) : (
  <EmptyState />
)}

// ❌ Avoid complex nested ternaries
{condition1 ? (
  condition2 ? <A /> : <B />
) : (
  condition3 ? <C /> : <D />
)}
```

---

## Pre-Commit Checklist

Before committing code, ensure:

- [ ] No direct `apiClient` usage in components
- [ ] All API calls in service layer
- [ ] Service methods wrapped in React Query hooks
- [ ] No `any` types
- [ ] Constants used for timeouts/messages
- [ ] Proper error handling with `apiRequest`
- [ ] TypeScript types defined for all data
- [ ] Components under 300 lines
- [ ] Code formatted with Prettier
- [ ] ESLint passing with no warnings
- [ ] Build passing (`npm run build`)
- [ ] Tests written for new features
- [ ] No console.logs in production code
- [ ] Accessibility attributes added (alt, aria-*)
- [ ] Dark mode variants included

---

## Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [React Query (TanStack Query)](https://tanstack.com/query/latest)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [shadcn/ui Components](https://ui.shadcn.com/)
- [React Testing Library](https://testing-library.com/react)

---

**Last Updated**: 2026-01-07  
**Version**: 1.0  
**Maintained By**: Development Team
