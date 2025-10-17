'use client';

import { useState } from 'react';
import { Loader2, UserPlus } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { useInviteMember } from '@/services';
import { UserService } from '@/services/users';
import { User } from '@/types/auth';
import { toast } from 'sonner';
import { MESSAGES } from '@/constants/messages';

interface AddMemberDialogProps {
    organizationId: number;
    existingMemberIds: number[];
    isOpen: boolean;
    onClose: () => void;
    onSuccess?: () => void;
}

export function AddMemberDialog({
    organizationId,
    existingMemberIds,
    isOpen,
    onClose,
    onSuccess,
}: AddMemberDialogProps) {
    const [email, setEmail] = useState('');
    const [role, setRole] = useState<'admin' | 'member' | 'viewer'>('member');
    const [searchingUser, setSearchingUser] = useState(false);
    const [foundUser, setFoundUser] = useState<User | null>(null);

    const inviteMember = useInviteMember();

    const handleSearchUser = async () => {
        if (!email.trim()) {
            toast.error(MESSAGES.ERROR.INVALID_EMAIL);
            return;
        }

        setSearchingUser(true);
        try {
            const result = await UserService.searchByEmail({
                query: email.trim(),
                limit: 1,
            });

            if (result.users.length > 0) {
                const user = result.users[0];
                const isAlreadyMember = existingMemberIds.includes(user.id);

                if (isAlreadyMember) {
                    toast.error(MESSAGES.ERROR.ALREADY_MEMBER);
                    setFoundUser(null);
                } else {
                    setFoundUser(user);
                }
            } else {
                toast.error(MESSAGES.ERROR.USER_NOT_FOUND);
                setFoundUser(null);
            }
        } catch (error) {
            toast.error(MESSAGES.ERROR.USER_NOT_FOUND);
            setFoundUser(null);
        } finally {
            setSearchingUser(false);
        }
    };

    const handleInvite = async () => {
        if (!foundUser) {
            toast.error('Please search and select a user first');
            return;
        }

        try {
            await inviteMember.mutateAsync({
                organizationId,
                data: {
                    user_id: foundUser.id,
                    role,
                },
            });

            // Reset and close
            setEmail('');
            setRole('member');
            setFoundUser(null);
            onClose();
            onSuccess?.();
        } catch (error) {
            // Error handled by service
        }
    };

    const handleClose = () => {
        setEmail('');
        setRole('member');
        setFoundUser(null);
        onClose();
    };

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
            <Card className="w-full max-w-md">
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <UserPlus className="w-5 h-5" />
                        Add Member
                    </CardTitle>
                    <CardDescription>
                        Search for a user by email and invite them to join this organization
                    </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                    <div className="space-y-2">
                        <label className="text-sm font-medium">User Email</label>
                        <div className="flex gap-2">
                            <input
                                type="email"
                                value={email}
                                onChange={(e) => {
                                    setEmail(e.target.value);
                                    setFoundUser(null);
                                }}
                                placeholder="user@example.com"
                                className="flex-1 px-3 py-2 border rounded-md"
                                onKeyDown={(e) => {
                                    if (e.key === 'Enter' && !searchingUser) {
                                        handleSearchUser();
                                    }
                                }}
                            />
                            <Button
                                onClick={handleSearchUser}
                                disabled={searchingUser || !email.trim()}
                                className="bg-orange-500 hover:bg-orange-600"
                            >
                                {searchingUser ? (
                                    <Loader2 className="w-4 h-4 animate-spin" />
                                ) : (
                                    'Search'
                                )}
                            </Button>
                        </div>
                    </div>

                    {foundUser && (
                        <div className="p-4 border rounded-lg bg-green-50 dark:bg-green-900/10">
                            <div className="flex items-center gap-3">
                                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-semibold">
                                    {foundUser.first_name?.[0] || foundUser.email[0].toUpperCase()}
                                </div>
                                <div className="flex-1">
                                    <div className="font-medium">
                                        {foundUser.first_name} {foundUser.last_name}
                                    </div>
                                    <div className="text-sm text-gray-600">{foundUser.email}</div>
                                </div>
                            </div>
                        </div>
                    )}

                    {foundUser && (
                        <div className="space-y-2">
                            <label className="text-sm font-medium">Role</label>
                            <select
                                value={role}
                                onChange={(e) => setRole(e.target.value as 'admin' | 'member' | 'viewer')}
                                className="w-full px-3 py-2 border rounded-md bg-white dark:bg-gray-800"
                            >
                                <option value="member">Member</option>
                                <option value="admin">Admin</option>
                                <option value="viewer">Viewer</option>
                            </select>
                        </div>
                    )}

                    <div className="flex gap-2 pt-4">
                        <Button
                            onClick={handleInvite}
                            disabled={!foundUser || inviteMember.isPending}
                            className="flex-1 bg-orange-500 hover:bg-orange-600"
                        >
                            {inviteMember.isPending ? (
                                <>
                                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                    Inviting...
                                </>
                            ) : (
                                <>
                                    <UserPlus className="w-4 h-4 mr-2" />
                                    Invite Member
                                </>
                            )}
                        </Button>
                        <Button variant="outline" onClick={handleClose}>
                            Cancel
                        </Button>
                    </div>
                </CardContent>
            </Card>
        </div>
    );
}
