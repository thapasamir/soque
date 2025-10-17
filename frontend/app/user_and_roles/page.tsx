'use client';

import { useRouter } from 'next/navigation';
import { useGetUserOrganizations } from '@/services';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { useEffect } from 'react';
import { Organization } from '@/types/organization';

/**
 * Main entry point for User and Roles management
 * Redirects to the first organization's detail page or shows create organization option
 */
export default function UserAndRolesPage() {
  const router = useRouter();
  const { data: userOrganizations, isLoading } = useGetUserOrganizations();

  useEffect(() => {
    if (!isLoading) {
      const orgs = (userOrganizations as Organization[]) || [];
      if (orgs.length > 0) {
        // Redirect to the first organization's users page
        router.replace(`/user_and_roles/users?orgId=${orgs[0].id}`);
      } else {
        // No organization - redirect to create organization
        router.replace('/user_and_roles/organization/create');
      }
    }
  }, [userOrganizations, isLoading, router]);

  return <PageLoadingSkeleton />;
}

