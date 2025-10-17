'use client';

import { useParams, useRouter } from 'next/navigation';
import { ArrowLeft, Check, X, UserPlus } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import {
  useGetOrganization,
  useGetPendingInvitations,
  useAcceptOrRejectInvitation,
} from '@/services';
import { formatDistanceToNow } from 'date-fns';
import Link from 'next/link';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { toast } from 'sonner';

export default function OrganizationInvitationsPage() {
  const params = useParams();
  const router = useRouter();
  const organizationId = parseInt(params.id as string);

  const { data: organization } = useGetOrganization(organizationId);
  const { data: invitations, isLoading } = useGetPendingInvitations(organizationId);
  const acceptOrReject = useAcceptOrRejectInvitation();

  const handleAction = async (memberId: number, action: 'accept' | 'reject') => {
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

  if (isLoading) {
    return <PageLoadingSkeleton />;
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link href={`/organizations/${organizationId}`}>
          <Button variant="ghost" size="icon">
            <ArrowLeft className="w-4 h-4" />
          </Button>
        </Link>
        <div>
          <h1 className="text-3xl font-bold">Pending Invitations</h1>
          <p className="text-gray-600 mt-1">
            Manage pending invitations for {organization?.name}
          </p>
        </div>
      </div>

      {/* Invitations List */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <UserPlus className="w-5 h-5" />
            Invitations ({invitations?.length || 0})
          </CardTitle>
          <CardDescription>
            Review and accept or reject pending membership requests
          </CardDescription>
        </CardHeader>
        <CardContent>
          {!invitations || invitations.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              <UserPlus className="w-12 h-12 mx-auto mb-4 text-gray-400" />
              <p className="text-lg font-medium">No pending invitations</p>
              <p className="text-sm">All invitations have been processed</p>
            </div>
          ) : (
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
                      <Badge 
                        variant="secondary"
                        className="bg-yellow-500 text-white"
                      >
                        {invitation.status.toUpperCase()}
                      </Badge>
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          variant="outline"
                          className="text-green-600 border-green-600 hover:bg-green-50"
                          onClick={() => handleAction(invitation.id, 'accept')}
                          disabled={acceptOrReject.isPending}
                        >
                          <Check className="w-4 h-4 mr-1" />
                          Accept
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          className="text-red-600 border-red-600 hover:bg-red-50"
                          onClick={() => handleAction(invitation.id, 'reject')}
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
          )}
        </CardContent>
      </Card>
    </div>
  );
}

