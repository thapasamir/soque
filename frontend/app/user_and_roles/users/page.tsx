'use client';

import { Suspense } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Users, UserPlus, Shield, Mail } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import {
  useGetOrganization,
  useGetOrganizationMembers,
  useGetPendingInvitations,
  useUpdateMemberRole,
  useGetCurrentUser,
  useAcceptOrRejectInvitation,
} from '@/services';
import { User } from '@/types/auth';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { toast } from 'sonner';
import Link from 'next/link';
import { AddMemberDialog, MemberListItem, InvitationListItem } from '@/components/user-roles';
import { MESSAGES } from '@/constants/messages';
import { useState } from 'react';

export const dynamic = 'force-dynamic';

function UsersContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const organizationId = parseInt(searchParams.get('orgId') || '0');

  const { data: organization, isLoading: orgLoading } = useGetOrganization(organizationId);
  const { data: members, isLoading: membersLoading } = useGetOrganizationMembers(organizationId);
  const { data: invitations, isLoading: invitationsLoading } = useGetPendingInvitations(organizationId);
  const { data: currentUser } = useGetCurrentUser();
  const user = currentUser as User | null | undefined;
  const updateMemberRole = useUpdateMemberRole();
  const acceptOrReject = useAcceptOrRejectInvitation();

  const [showAddMemberDialog, setShowAddMemberDialog] = useState(false);

  const isLoading = orgLoading || membersLoading || invitationsLoading;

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

  const userMember = members?.find((m) => m.user_id === user?.id);
  const isAdmin = userMember?.role === 'admin';

  const handleRoleChange = async (memberId: number, newRole: 'admin' | 'member' | 'viewer') => {
    try {
      await updateMemberRole.mutateAsync({
        organizationId,
        memberId,
        role: newRole,
      });
      toast.success(MESSAGES.SUCCESS.ROLE_UPDATED);
    } catch (error) {
      // Error handled by service
    }
  };

  const handleInvitationAction = async (memberId: number, action: 'accept' | 'reject') => {
    try {
      await acceptOrReject.mutateAsync({
        organizationId,
        memberId,
        action,
      });
      toast.success(
        action === 'accept'
          ? MESSAGES.SUCCESS.INVITATION_ACCEPTED
          : MESSAGES.SUCCESS.INVITATION_REJECTED
      );
    } catch (error) {
      // Error handled by service
    }
  };

  const existingMemberIds = members?.map(m => m.user_id) || [];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <Users className="w-8 h-8 text-orange-500" />
            <div>
              <h1 className="text-3xl font-bold">Users</h1>
              <p className="text-gray-600 mt-1">{organization.name}</p>
            </div>
          </div>
        </div>
        <div className="flex gap-2">
          <Link href={`/user_and_roles/roles?orgId=${organizationId}`}>
            <Button variant="outline">
              <Shield className="w-4 h-4 mr-2" />
              Roles & Permissions
            </Button>
          </Link>
          {isAdmin && (
            <Button
              onClick={() => setShowAddMemberDialog(true)}
              className="bg-orange-500 hover:bg-orange-600"
            >
              <UserPlus className="w-4 h-4 mr-2" />
              Add Member
            </Button>
          )}
        </div>
      </div>

      {/* Pending Invitations Section (Admin Only) */}
      {isAdmin && invitations && invitations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Mail className="w-5 h-5" />
              Pending Invitations ({invitations.length})
            </CardTitle>
            <CardDescription>
              Accept or reject pending join requests
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {invitations.map((invitation) => (
                <InvitationListItem
                  key={invitation.id}
                  invitation={invitation}
                  onAccept={(id) => handleInvitationAction(id, 'accept')}
                  onReject={(id) => handleInvitationAction(id, 'reject')}
                />
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Members List */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Users className="w-5 h-5" />
            Members ({members?.length || 0})
          </CardTitle>
          <CardDescription>
            Manage organization members and their roles
          </CardDescription>
        </CardHeader>
        <CardContent>
          {!members || members.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No members found
            </div>
          ) : (
            <div className="space-y-3">
              {members.map((member) => (
                <MemberListItem
                  key={member.id}
                  member={member}
                  isCurrentUser={member.user_id === user?.id}
                  isAdmin={isAdmin}
                  onRoleChange={handleRoleChange}
                />
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Add Member Dialog */}
      <AddMemberDialog
        organizationId={organizationId}
        existingMemberIds={existingMemberIds}
        isOpen={showAddMemberDialog}
        onClose={() => setShowAddMemberDialog(false)}
      />
    </div>
  );
}

export default function UsersPage() {
  return (
    <Suspense fallback={<PageLoadingSkeleton />}>
      <UsersContent />
    </Suspense>
  );
}
