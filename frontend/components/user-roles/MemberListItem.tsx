'use client';

import { useState } from 'react';
import { ChevronDown } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { formatDistanceToNow } from 'date-fns';
import { OrganizationMember } from '@/types/organization';

interface MemberListItemProps {
    member: OrganizationMember;
    isCurrentUser: boolean;
    isAdmin: boolean;
    onRoleChange: (memberId: number, newRole: 'admin' | 'member' | 'viewer') => Promise<void>;
}

export function MemberListItem({
    member,
    isCurrentUser,
    isAdmin,
    onRoleChange,
}: MemberListItemProps) {
    const [isEditing, setIsEditing] = useState(false);

    const userName = member.user
        ? `${member.user.first_name || ''} ${member.user.last_name || ''}`.trim() || member.user.email
        : 'Unknown User';

    const handleRoleChange = async (newRole: 'admin' | 'member' | 'viewer') => {
        if (newRole !== member.role) {
            await onRoleChange(member.id, newRole);
        }
        setIsEditing(false);
    };

    return (
        <div className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors">
            <div className="flex items-center gap-3 flex-1">
                <div className="w-12 h-12 rounded-full bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-semibold">
                    {userName.charAt(0).toUpperCase()}
                </div>
                <div className="flex-1">
                    <div className="flex items-center gap-2">
                        <div className="font-medium">{userName}</div>
                        {isCurrentUser && (
                            <Badge variant="outline" className="text-xs">
                                You
                            </Badge>
                        )}
                    </div>
                    <div className="text-sm text-gray-500">{member.user?.email}</div>
                    {member.joined_at && (
                        <div className="text-xs text-gray-400 mt-1">
                            Joined {formatDistanceToNow(new Date(member.joined_at), { addSuffix: true })}
                        </div>
                    )}
                </div>
            </div>
            <div className="flex items-center gap-2">
                {isEditing ? (
                    <div className="flex items-center gap-2">
                        <select
                            defaultValue={member.role}
                            onChange={(e) => handleRoleChange(e.target.value as 'admin' | 'member' | 'viewer')}
                            className="px-3 py-1 border rounded-md bg-white dark:bg-gray-800"
                        >
                            <option value="admin">Admin</option>
                            <option value="member">Member</option>
                            <option value="viewer">Viewer</option>
                        </select>
                        <Button size="sm" variant="ghost" onClick={() => setIsEditing(false)}>
                            Cancel
                        </Button>
                    </div>
                ) : (
                    <div className="flex items-center gap-2">
                        <Badge
                            variant={member.role === 'admin' ? 'default' : 'secondary'}
                            className={member.role === 'admin' ? 'bg-orange-500' : ''}
                        >
                            {member.role.toUpperCase()}
                        </Badge>
                        {isAdmin && !isCurrentUser && (
                            <Button size="sm" variant="ghost" onClick={() => setIsEditing(true)}>
                                <ChevronDown className="w-4 h-4" />
                            </Button>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}
