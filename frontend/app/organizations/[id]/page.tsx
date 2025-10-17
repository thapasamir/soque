'use client';

import { useParams, useRouter } from 'next/navigation';
import { Building2, Users, Mail, Calendar, UserPlus, ChevronDown, Check, X, Trash2, Shield } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import {
  useGetOrganization,
  useGetOrganizationMembers,
  useGetPendingInvitations,
  useLeaveOrganization,
  useUpdateMemberRole,
  useAcceptOrRejectInvitation,
} from '@/services';
import { formatDistanceToNow } from 'date-fns';
import Link from 'next/link';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { toast } from 'sonner';
import { useGetCurrentUser } from '@/services';
import { useState } from 'react';
import { User } from '@/types/auth';

export default function OrganizationDetailPage() {
  const params = useParams();
  const router = useRouter();
  const organizationId = parseInt(params.id as string);

  const { data: organization, isLoading: orgLoading } = useGetOrganization(organizationId);
  const { data: members, isLoading: membersLoading } = useGetOrganizationMembers(organizationId);
  const { data: invitations, isLoading: invitationsLoading } = useGetPendingInvitations(organizationId);
  const { data: currentUser } = useGetCurrentUser();
  // Type assertion for currentUser to handle nullable type
  const user = currentUser as User | null | undefined;
  const leaveOrganization = useLeaveOrganization();
  const updateMemberRole = useUpdateMemberRole();
  const acceptOrReject = useAcceptOrRejectInvitation();
  const [editingRoleId, setEditingRoleId] = useState<number | null>(null);

  const handleLeave = async () => {
    if (!confirm('Are you sure you want to leave this organization?')) {
      return;
    }

    try {
      await leaveOrganization.mutateAsync({ organization_id: organizationId });
      toast.success('Left organization successfully');
      router.push('/organizations');
    } catch (error) {
      // Error handled by service
    }
  };

  const handleRoleChange = async (memberId: number, newRole: 'admin' | 'member' | 'viewer') => {
    try {
      await updateMemberRole.mutateAsync({
        organizationId,
        memberId,
        role: newRole,
      });
      setEditingRoleId(null);
      toast.success('Role updated successfully');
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
      toast.success(`Invitation ${action}ed successfully`);
    } catch (error) {
      // Error handled by service
    }
  };

  const handleRemoveMember = async (memberId: number, memberName: string) => {
    if (!confirm(`Are you sure you want to remove ${memberName} from this organization?`)) {
      return;
    }
    // TODO: Implement remove member endpoint
    toast.error('Remove member functionality not yet implemented');
  };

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
  const isMember = userMember?.status === 'accepted';

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <Building2 className="w-8 h-8 text-orange-500" />
            <div>
              <h1 className="text-3xl font-bold">Users and Organization</h1>
              <p className="text-gray-600 mt-1">{organization.name} - {organization.description || 'No description'}</p>
            </div>
          </div>
        </div>
        <div className="flex gap-2">
          {isMember && (
            <Button variant="outline" onClick={handleLeave} disabled={leaveOrganization.isPending}>
              Leave Organization
            </Button>
          )}
        </div>
      </div>

      {/* Organization Info */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Organization Information</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-2">
              <Mail className="w-4 h-4 text-gray-500" />
              <span className="text-sm">{organization.email}</span>
            </div>
            <div className="flex items-center gap-2">
              <Calendar className="w-4 h-4 text-gray-500" />
              <span className="text-sm">
                Created {formatDistanceToNow(new Date(organization.created_at), { addSuffix: true })}
              </span>
            </div>
            <div className="flex gap-2">
              {organization.is_active ? (
                <Badge variant="default" className="bg-green-500">
                  Active
                </Badge>
              ) : (
                <Badge variant="secondary">Inactive</Badge>
              )}
              {organization.is_blocked && (
                <Badge variant="destructive">Blocked</Badge>
              )}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Your Role</CardTitle>
          </CardHeader>
          <CardContent>
            {userMember ? (
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <Badge variant={userMember.role === 'admin' ? 'default' : 'secondary'}>
                    {userMember.role.toUpperCase()}
                  </Badge>
                  <Badge
                    variant={
                      userMember.status === 'accepted'
                        ? 'default'
                        : userMember.status === 'pending'
                        ? 'secondary'
                        : 'destructive'
                    }
                  >
                    {userMember.status.toUpperCase()}
                  </Badge>
                </div>
                {userMember.joined_at && (
                  <p className="text-sm text-gray-600">
                    Joined {formatDistanceToNow(new Date(userMember.joined_at), { addSuffix: true })}
                  </p>
                )}
              </div>
            ) : (
              <p className="text-sm text-gray-600">You are not a member of this organization</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Pending Invitations Section (Admin Only) */}
      {isAdmin && invitations && invitations.length > 0 && (
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="flex items-center gap-2">
                  <UserPlus className="w-5 h-5" />
                  Pending Invitations ({invitations.length})
                </CardTitle>
                <CardDescription>Review and accept or reject pending membership requests</CardDescription>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {invitations.map((invitation) => {
                const userName = invitation.user
                  ? `${invitation.user.first_name} ${invitation.user.last_name}`
                  : `User ${invitation.user_id}`;
                const userInitials = invitation.user
                  ? `${invitation.user.first_name[0]}${invitation.user.last_name[0]}`
                  : invitation.user_id.toString().slice(-2);
                const userEmail = invitation.user?.email || 'N/A';
                
                return (
                  <div
                    key={invitation.id}
                    className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex items-center gap-4 flex-1">
                      <div className="w-12 h-12 rounded-full bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-semibold text-sm">
                        {userInitials}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <div className="font-medium">{userName}</div>
                          {invitation.user?.is_verified && (
                            <Badge variant="outline" className="text-xs">
                              ✓ Verified
                            </Badge>
                          )}
                        </div>
                        <div className="text-sm text-gray-600">{userEmail}</div>
                        <div className="text-xs text-gray-500 mt-1">
                          {invitation.invited_at &&
                            `Invited ${formatDistanceToNow(new Date(invitation.invited_at), { addSuffix: true })}`}
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-4">
                      <Badge 
                        variant="secondary"
                        className={invitation.role === 'admin' ? 'bg-orange-500 text-white' : ''}
                      >
                        {invitation.role.toUpperCase()}
                      </Badge>
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          variant="outline"
                          className="text-green-600 border-green-600 hover:bg-green-50"
                          onClick={() => handleInvitationAction(invitation.id, 'accept')}
                          disabled={acceptOrReject.isPending}
                        >
                          <Check className="w-4 h-4 mr-1" />
                          Accept
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          className="text-red-600 border-red-600 hover:bg-red-50"
                          onClick={() => handleInvitationAction(invitation.id, 'reject')}
                          disabled={acceptOrReject.isPending}
                        >
                          <X className="w-4 h-4 mr-1" />
                          Reject
                        </Button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Roles & Permissions Section */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="flex items-center gap-2">
                <Shield className="w-5 h-5" />
                Roles & Permissions
              </CardTitle>
              <CardDescription>Manage member roles and permissions (Admin only)</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-2 text-sm text-gray-600">
            <div className="flex items-center gap-2">
              <Badge variant="default" className="bg-orange-500">ADMIN</Badge>
              <span>Full access: manage members, roles, invitations, and organization settings</span>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant="secondary">MEMBER</Badge>
              <span>Can create and manage posts, view organization content</span>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant="secondary">VIEWER</Badge>
              <span>Read-only access: can view organization content</span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Members */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="flex items-center gap-2">
                <Users className="w-5 h-5" />
                Members ({members?.length || 0})
              </CardTitle>
              <CardDescription>Active members of this organization</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {!members || members.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No members found
            </div>
          ) : (
            <div className="space-y-4">
              {members.map((member) => {
                const userName = member.user
                  ? `${member.user.first_name} ${member.user.last_name}`
                  : `User ${member.user_id}`;
                const userInitials = member.user
                  ? `${member.user.first_name[0]}${member.user.last_name[0]}`
                  : member.user_id.toString().slice(-2);
                const userEmail = member.user?.email || 'N/A';
                
                return (
                  <div
                    key={member.id}
                    className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex items-center gap-4 flex-1">
                      <div className="w-12 h-12 rounded-full bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-semibold text-sm">
                        {userInitials}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <div className="font-medium">{userName}</div>
                          {member.user?.is_verified && (
                            <Badge variant="outline" className="text-xs">
                              ✓ Verified
                            </Badge>
                          )}
                        </div>
                        <div className="text-sm text-gray-600">{userEmail}</div>
                        <div className="text-xs text-gray-500 mt-1">
                          {member.joined_at &&
                            `Joined ${formatDistanceToNow(new Date(member.joined_at), { addSuffix: true })}`}
                        </div>
                      </div>
                    </div>
                    <div className="flex gap-2 items-center">
                      {isAdmin && editingRoleId === member.id ? (
                        <select
                          value={member.role}
                          onChange={(e) => {
                            const newRole = e.target.value as 'admin' | 'member' | 'viewer';
                            if (newRole !== member.role) {
                              handleRoleChange(member.id, newRole);
                            } else {
                              setEditingRoleId(null);
                            }
                          }}
                          onBlur={() => setEditingRoleId(null)}
                          className="px-3 py-1 border rounded-md text-sm font-medium bg-white focus:outline-none focus:ring-2 focus:ring-orange-500"
                          autoFocus
                        >
                          <option value="admin">ADMIN</option>
                          <option value="member">MEMBER</option>
                          <option value="viewer">VIEWER</option>
                        </select>
                      ) : (
                        <Badge 
                          variant={member.role === 'admin' ? 'default' : 'secondary'}
                          className={member.role === 'admin' ? 'bg-orange-500 cursor-pointer hover:bg-orange-600' : isAdmin ? 'cursor-pointer hover:bg-gray-300' : ''}
                          onClick={() => isAdmin && member.user_id !== user?.id && setEditingRoleId(member.id)}
                        >
                          {member.role.toUpperCase()}
                          {isAdmin && member.user_id !== user?.id && (
                            <ChevronDown className="w-3 h-3 ml-1 inline" />
                          )}
                        </Badge>
                      )}
                      <Badge
                        variant={
                          member.status === 'accepted'
                            ? 'default'
                            : member.status === 'pending'
                            ? 'secondary'
                            : 'destructive'
                        }
                        className={
                          member.status === 'accepted'
                            ? 'bg-green-500'
                            : member.status === 'pending'
                            ? 'bg-yellow-500'
                            : ''
                        }
                      >
                        {member.status.toUpperCase()}
                      </Badge>
                      {isAdmin && member.user_id !== user?.id && (
                        <Button
                          size="sm"
                          variant="ghost"
                          className="text-red-600 hover:text-red-700 hover:bg-red-50"
                          onClick={() => handleRemoveMember(member.id, userName)}
                          title="Remove member"
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

