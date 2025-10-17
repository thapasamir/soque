'use client';

import { Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { Shield, Check, X, Users } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useGetOrganization } from '@/services';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import Link from 'next/link';
import { Button } from '@/components/ui/button';

export const dynamic = 'force-dynamic';

// Permission definitions matching backend
const PERMISSIONS = {
  POST_CREATE: 'Create Posts',
  POST_READ: 'View Posts',
  POST_UPDATE: 'Edit Posts',
  POST_DELETE: 'Delete Posts',
  POST_PUBLISH: 'Publish Posts',
  ORG_MANAGE: 'Manage Organization',
  ORG_INVITE: 'Invite Members',
  ORG_MEMBER_MANAGE: 'Manage Members',
};

const ROLE_PERMISSIONS = {
  admin: [
    'POST_CREATE',
    'POST_READ',
    'POST_UPDATE',
    'POST_DELETE',
    'POST_PUBLISH',
    'ORG_MANAGE',
    'ORG_INVITE',
    'ORG_MEMBER_MANAGE',
  ],
  member: [
    'POST_CREATE',
    'POST_READ',
    'POST_UPDATE',
    'POST_DELETE',
    'POST_PUBLISH',
  ],
  viewer: [
    'POST_READ',
  ],
};

function PermissionsContent() {
  const searchParams = useSearchParams();
  const organizationId = parseInt(searchParams.get('orgId') || '0');

  const { data: organization, isLoading } = useGetOrganization(organizationId);

  if (isLoading) {
    return <PageLoadingSkeleton />;
  }

  if (!organization) {
    return (
      <div className="p-6">
        <div className="text-red-500">Organization not found</div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <Shield className="w-8 h-8 text-orange-500" />
            <div>
              <h1 className="text-3xl font-bold">Roles & Permissions</h1>
              <p className="text-gray-600 mt-1">{organization.name}</p>
            </div>
          </div>
        </div>
        <div className="flex gap-2">
          <Link href={`/user_and_roles/users?orgId=${organizationId}`}>
            <Button variant="outline">
              <Users className="w-4 h-4 mr-2" />
              Manage Users
            </Button>
          </Link>
        </div>
      </div>

      {/* Roles Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Admin Role */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <Badge className="bg-orange-500">Admin</Badge>
              </CardTitle>
            </div>
            <CardDescription>Full access to all features</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {Object.keys(PERMISSIONS).map((permKey) => {
                const hasPermission = ROLE_PERMISSIONS.admin.includes(permKey);
                return (
                  <div key={permKey} className="flex items-center justify-between p-2 rounded">
                    <span className="text-sm">{PERMISSIONS[permKey as keyof typeof PERMISSIONS]}</span>
                    {hasPermission ? (
                      <Check className="w-4 h-4 text-green-500" />
                    ) : (
                      <X className="w-4 h-4 text-gray-300" />
                    )}
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>

        {/* Member Role */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <Badge className="bg-blue-500">Member</Badge>
              </CardTitle>
            </div>
            <CardDescription>Standard access for team members</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {Object.keys(PERMISSIONS).map((permKey) => {
                const hasPermission = ROLE_PERMISSIONS.member.includes(permKey);
                return (
                  <div key={permKey} className="flex items-center justify-between p-2 rounded">
                    <span className="text-sm">{PERMISSIONS[permKey as keyof typeof PERMISSIONS]}</span>
                    {hasPermission ? (
                      <Check className="w-4 h-4 text-green-500" />
                    ) : (
                      <X className="w-4 h-4 text-gray-300" />
                    )}
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>

        {/* Viewer Role */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <Badge variant="outline">Viewer</Badge>
              </CardTitle>
            </div>
            <CardDescription>Read-only access</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {Object.keys(PERMISSIONS).map((permKey) => {
                const hasPermission = ROLE_PERMISSIONS.viewer.includes(permKey);
                return (
                  <div key={permKey} className="flex items-center justify-between p-2 rounded">
                    <span className="text-sm">{PERMISSIONS[permKey as keyof typeof PERMISSIONS]}</span>
                    {hasPermission ? (
                      <Check className="w-4 h-4 text-green-500" />
                    ) : (
                      <X className="w-4 h-4 text-gray-300" />
                    )}
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Permission Details */}
      <Card>
        <CardHeader>
          <CardTitle>Permission Details</CardTitle>
          <CardDescription>
            Understanding what each permission allows
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div>
              <h4 className="font-semibold mb-2">Post Permissions</h4>
              <ul className="space-y-1 text-sm text-gray-600">
                <li><strong>Create Posts:</strong> Create new posts in the organization</li>
                <li><strong>View Posts:</strong> Read and view all posts</li>
                <li><strong>Edit Posts:</strong> Modify existing posts (members can only edit their own)</li>
                <li><strong>Delete Posts:</strong> Remove posts (members can only delete their own)</li>
                <li><strong>Publish Posts:</strong> Schedule and publish posts to social media</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-2">Organization Permissions</h4>
              <ul className="space-y-1 text-sm text-gray-600">
                <li><strong>Manage Organization:</strong> Update organization settings and information</li>
                <li><strong>Invite Members:</strong> Send invitations to new users</li>
                <li><strong>Manage Members:</strong> Update member roles and remove members</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

export default function PermissionsPage() {
  return (
    <Suspense fallback={<PageLoadingSkeleton />}>
      <PermissionsContent />
    </Suspense>
  );
}

