'use client';

import { Suspense } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import { useGetOrganization } from '@/services';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { useEffect } from 'react';

export const dynamic = 'force-dynamic';

/**
 * Roles page - redirects to permissions page
 */
function RolesContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const organizationId = parseInt(searchParams.get('orgId') || '0');
  const { data: organization, isLoading } = useGetOrganization(organizationId);

  useEffect(() => {
    if (!isLoading && organizationId) {
      router.replace(`/user_and_roles/permissions?orgId=${organizationId}`);
    }
  }, [organizationId, isLoading, router]);

  if (isLoading) {
    return <PageLoadingSkeleton />;
  }

  return null;
}

export default function RolesPage() {
  return (
    <Suspense fallback={<PageLoadingSkeleton />}>
      <RolesContent />
    </Suspense>
  );
}
