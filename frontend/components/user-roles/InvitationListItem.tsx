'use client';

import { Check, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { formatDistanceToNow } from 'date-fns';

interface InvitationListItemProps {
    invitation: {
        id: number;
        user?: {
            first_name?: string;
            last_name?: string;
            email: string;
        };
        invited_at?: string;
    };
    onAccept: (invitationId: number) => Promise<void>;
    onReject: (invitationId: number) => Promise<void>;
}

export function InvitationListItem({
    invitation,
    onAccept,
    onReject,
}: InvitationListItemProps) {
    const userName = invitation.user
        ? `${invitation.user.first_name || ''} ${invitation.user.last_name || ''}`.trim() || invitation.user.email
        : 'Unknown User';

    return (
        <div className="flex items-center justify-between p-4 border rounded-lg">
            <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-semibold">
                    {userName.charAt(0).toUpperCase()}
                </div>
                <div>
                    <div className="font-medium">{userName}</div>
                    <div className="text-sm text-gray-500">{invitation.user?.email}</div>
                    {invitation.invited_at && (
                        <div className="text-xs text-gray-400 mt-1">
                            Invited {formatDistanceToNow(new Date(invitation.invited_at), { addSuffix: true })}
                        </div>
                    )}
                </div>
            </div>
            <div className="flex gap-2">
                <Button
                    size="sm"
                    variant="outline"
                    className="text-green-600 hover:text-green-700 hover:bg-green-50"
                    onClick={() => onAccept(invitation.id)}
                >
                    <Check className="w-4 h-4 mr-1" />
                    Accept
                </Button>
                <Button
                    size="sm"
                    variant="outline"
                    className="text-red-600 hover:text-red-700 hover:bg-red-50"
                    onClick={() => onReject(invitation.id)}
                >
                    <X className="w-4 h-4 mr-1" />
                    Reject
                </Button>
            </div>
        </div>
    );
}
