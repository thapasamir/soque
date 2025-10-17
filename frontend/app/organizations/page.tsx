'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Building2, Clock, Check, X, Users, Sparkles, ArrowRight, Mail, FileText, Plus, Loader2, Shield, Trash2, UserPlus, Calendar, ChevronDown } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import {
  useGetUserOrganizations,
  useGetUserPendingRequests,
  useCreateOrganization,
  useGetOrganization,
  useGetOrganizationMembers,
  useGetPendingInvitations,
  useLeaveOrganization,
  useUpdateMemberRole,
  useAcceptOrRejectInvitation,
  useGetCurrentUser,
  useInviteMember,
} from '@/services';
import { Organization, OrganizationMember } from '@/types/organization';
import { User } from '@/types/auth';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { toast } from 'sonner';
import { formatDistanceToNow } from 'date-fns';
import apiClient from '@/lib/api-client';

export default function OrganizationsPage() {
  const router = useRouter();
  const { data: userOrganizations, isLoading: orgsLoading, error: orgsError } = useGetUserOrganizations();
  const { data: pendingRequests, isLoading: pendingLoading, error: pendingError } = useGetUserPendingRequests();
  const createOrganization = useCreateOrganization();
  const { data: currentUser } = useGetCurrentUser();
  // Type assertion for currentUser to handle nullable type
  const user = currentUser as User | null | undefined;
  
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    description: '',
  });
  const [errors, setErrors] = useState<Record<string, string>>({});

  const isLoading = orgsLoading || pendingLoading;
  
  // Handle errors silently - show UI based on data availability
  // If there's an error but no data, treat as empty arrays
  const safeUserOrganizations = (userOrganizations as Organization[]) || [];
  const safePendingRequests = (pendingRequests as OrganizationMember[]) || [];

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Organization name is required';
    } else if (formData.name.trim().length < 2) {
      newErrors.name = 'Organization name must be at least 2 characters';
    }

    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    try {
      const organization = await createOrganization.mutateAsync({
        name: formData.name.trim(),
        email: formData.email.trim(),
        description: formData.description.trim() || undefined,
      });

      toast.success('Organization created successfully!');
      
      // Reset form
      setFormData({ name: '', email: '', description: '' });
      setErrors({});
      setShowCreateForm(false);
      
      // Redirect to the new organization detail page
      router.push(`/organizations/${organization.id}`);
    } catch (error) {
      // Error is handled by the service
    }
  };

  if (isLoading) {
    return <PageLoadingSkeleton />;
  }

  // If user has accepted organizations, show the organization detail page content
  if (safeUserOrganizations.length > 0) {
    return <OrganizationDetailContent organizationId={safeUserOrganizations[0].id} />;
  }

  const hasPendingRequests = safePendingRequests.length > 0;

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-amber-50 to-yellow-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 p-6">
      <div className="max-w-5xl mx-auto space-y-8">
        {/* Hero Header */}
        <div className="text-center space-y-4 animate-in fade-in-0 slide-in-from-top-4 duration-500">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-gradient-to-br from-orange-500 to-red-500 shadow-lg mb-4">
            <Users className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent">
            Users and Organization
          </h1>
          <p className="text-lg text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            Create your organization or manage your pending join requests
          </p>
        </div>

        {/* Pending Join Requests Section */}
        {hasPendingRequests && (
          <div className="animate-in fade-in-0 slide-in-from-left-4 duration-500">
            <Card className="border-2 border-yellow-200 dark:border-yellow-800 bg-gradient-to-br from-yellow-50/50 to-orange-50/50 dark:from-yellow-900/10 dark:to-orange-900/10 shadow-xl">
              <CardHeader className="pb-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="p-2 rounded-lg bg-yellow-100 dark:bg-yellow-900/30">
                      <Clock className="w-6 h-6 text-yellow-600 dark:text-yellow-400" />
                    </div>
                    <div>
                      <CardTitle className="text-2xl">Pending Join Requests</CardTitle>
                      <CardDescription className="text-base mt-1">
                        {safePendingRequests.length} {safePendingRequests.length === 1 ? 'request' : 'requests'} awaiting approval
                      </CardDescription>
                    </div>
                  </div>
                  <Badge variant="secondary" className="bg-yellow-500 text-white text-sm px-3 py-1">
                    {safePendingRequests.length}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {safePendingRequests.map((request, index) => (
                    <PendingRequestItem 
                      key={request.id} 
                      request={request}
                      index={index}
                    />
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Create Organization Section */}
        <div className="animate-in fade-in-0 slide-in-from-right-4 duration-500">
          <Card className="border-2 border-orange-200 dark:border-orange-800 bg-gradient-to-br from-white to-orange-50/30 dark:from-gray-900 dark:to-orange-900/10 shadow-xl overflow-hidden">
            {!showCreateForm ? (
              <>
                <CardHeader className="pb-6">
                  <div className="flex items-start justify-between">
                    <div className="space-y-3">
                      <div className="flex items-center gap-3">
                        <div className="p-3 rounded-xl bg-gradient-to-br from-orange-500 to-red-500 shadow-lg">
                          <Sparkles className="w-6 h-6 text-white" />
                        </div>
                        <div>
                          <CardTitle className="text-2xl">Get Started</CardTitle>
                          <CardDescription className="text-base mt-1">
                            Create your organization and start collaborating with your team
                          </CardDescription>
                        </div>
                      </div>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
                        <div className="flex items-start gap-3 p-4 rounded-lg bg-white/50 dark:bg-gray-800/50 border border-orange-100 dark:border-orange-900/50">
                          <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30">
                            <Users className="w-5 h-5 text-orange-600 dark:text-orange-400" />
                          </div>
                          <div>
                            <div className="font-semibold text-sm">Team Collaboration</div>
                            <div className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                              Work together seamlessly
                            </div>
                          </div>
                        </div>
                        <div className="flex items-start gap-3 p-4 rounded-lg bg-white/50 dark:bg-gray-800/50 border border-orange-100 dark:border-orange-900/50">
                          <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30">
                            <Building2 className="w-5 h-5 text-orange-600 dark:text-orange-400" />
                          </div>
                          <div>
                            <div className="font-semibold text-sm">Organized Workspace</div>
                            <div className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                              Manage everything in one place
                            </div>
                          </div>
                        </div>
                        <div className="flex items-start gap-3 p-4 rounded-lg bg-white/50 dark:bg-gray-800/50 border border-orange-100 dark:border-orange-900/50">
                          <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30">
                            <Sparkles className="w-5 h-5 text-orange-600 dark:text-orange-400" />
                          </div>
                          <div>
                            <div className="font-semibold text-sm">Easy Setup</div>
                            <div className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                              Get started in minutes
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="pt-0">
                  <Button
                    onClick={() => setShowCreateForm(true)}
                    size="lg"
                    className="w-full bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white shadow-lg hover:shadow-xl transition-all duration-200 h-12 text-base font-semibold"
                  >
                    <Plus className="w-5 h-5 mr-2" />
                    Create New Organization
                    <ArrowRight className="w-5 h-5 ml-2" />
                  </Button>
                </CardContent>
              </>
            ) : (
              <>
                <CardHeader className="border-b border-orange-100 dark:border-orange-900/50 bg-gradient-to-r from-orange-50/50 to-red-50/50 dark:from-orange-900/10 dark:to-red-900/10">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-gradient-to-br from-orange-500 to-red-500">
                        <Building2 className="w-6 h-6 text-white" />
                      </div>
                      <div>
                        <CardTitle className="text-2xl">Create New Organization</CardTitle>
                        <CardDescription className="text-base mt-1">
                          Fill in the details below to set up your organization
                        </CardDescription>
                      </div>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => {
                        setShowCreateForm(false);
                        setFormData({ name: '', email: '', description: '' });
                        setErrors({});
                      }}
                    >
                      <X className="w-5 h-5" />
                    </Button>
                  </div>
                </CardHeader>
                <CardContent className="pt-6">
                  <form onSubmit={handleSubmit} className="space-y-6">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      {/* Name */}
                      <div className="space-y-2 md:col-span-2">
                        <Label htmlFor="name" className="text-sm font-semibold flex items-center gap-2">
                          <Building2 className="w-4 h-4 text-orange-500" />
                          Organization Name <span className="text-red-500">*</span>
                        </Label>
                        <Input
                          id="name"
                          value={formData.name}
                          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                          placeholder="e.g., Acme Inc., Tech Solutions"
                          className={`h-11 bg-white/50 dark:bg-gray-800/50 border-2 ${
                            errors.name 
                              ? 'border-red-500 focus:border-red-500' 
                              : 'border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400'
                          } transition-colors`}
                        />
                        {errors.name && (
                          <p className="text-sm text-red-500 flex items-center gap-1">
                            <X className="w-3 h-3" />
                            {errors.name}
                          </p>
                        )}
                      </div>

                      {/* Email */}
                      <div className="space-y-2 md:col-span-2">
                        <Label htmlFor="email" className="text-sm font-semibold flex items-center gap-2">
                          <Mail className="w-4 h-4 text-orange-500" />
                          Email Address <span className="text-red-500">*</span>
                        </Label>
                        <Input
                          id="email"
                          type="email"
                          value={formData.email}
                          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                          placeholder="contact@yourorganization.com"
                          className={`h-11 bg-white/50 dark:bg-gray-800/50 border-2 ${
                            errors.email 
                              ? 'border-red-500 focus:border-red-500' 
                              : 'border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400'
                          } transition-colors`}
                        />
                        {errors.email && (
                          <p className="text-sm text-red-500 flex items-center gap-1">
                            <X className="w-3 h-3" />
                            {errors.email}
                          </p>
                        )}
                      </div>

                      {/* Description */}
                      <div className="space-y-2 md:col-span-2">
                        <Label htmlFor="description" className="text-sm font-semibold flex items-center gap-2">
                          <FileText className="w-4 h-4 text-orange-500" />
                          Description
                          <span className="text-gray-400 font-normal text-xs ml-1">(optional)</span>
                        </Label>
                        <Textarea
                          id="description"
                          value={formData.description}
                          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                          placeholder="Tell us about your organization... What do you do? What's your mission?"
                          rows={4}
                          maxLength={1000}
                          className="bg-white/50 dark:bg-gray-800/50 border-2 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400 transition-colors resize-none"
                        />
                        <div className="flex items-center justify-between">
                          <p className="text-xs text-gray-500">
                            {formData.description.length}/1000 characters
                          </p>
                          {formData.description.length > 0 && (
                            <Badge variant="outline" className="text-xs">
                              {formData.description.length < 50 ? 'Add more details' : 'Good length'}
                            </Badge>
                          )}
                        </div>
                      </div>
                    </div>

                    {/* Actions */}
                    <div className="flex gap-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                      <Button
                        type="submit"
                        size="lg"
                        disabled={createOrganization.isPending}
                        className="flex-1 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white shadow-lg hover:shadow-xl transition-all duration-200 h-12 font-semibold"
                      >
                        {createOrganization.isPending ? (
                          <>
                            <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                            Creating...
                          </>
                        ) : (
                          <>
                            <Sparkles className="w-5 h-5 mr-2" />
                            Create Organization
                          </>
                        )}
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        size="lg"
                        onClick={() => {
                          setShowCreateForm(false);
                          setFormData({ name: '', email: '', description: '' });
                          setErrors({});
                        }}
                        className="h-12 px-6"
                      >
                        Cancel
                      </Button>
                    </div>
                  </form>
                </CardContent>
              </>
            )}
          </Card>
        </div>

        {/* Empty State - No pending requests and form not shown */}
        {!hasPendingRequests && !showCreateForm && (
          <div className="text-center py-12 animate-in fade-in-0 duration-500">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gradient-to-br from-orange-100 to-red-100 dark:from-orange-900/30 dark:to-red-900/30 mb-4">
              <Building2 className="w-8 h-8 text-orange-500" />
            </div>
            <p className="text-gray-600 dark:text-gray-400 text-lg">
              Ready to create your first organization?
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

// Component to display organization detail content when user is already in an organization
function OrganizationDetailContent({ organizationId }: { organizationId: number }) {
  const router = useRouter();
  const { data: organization, isLoading: orgLoading } = useGetOrganization(organizationId);
  const { data: members, isLoading: membersLoading } = useGetOrganizationMembers(organizationId);
  const { data: invitations, isLoading: invitationsLoading } = useGetPendingInvitations(organizationId);
  const { data: currentUser } = useGetCurrentUser();
  // Type assertion for currentUser to handle nullable type
  const user = currentUser as User | null | undefined;
  const leaveOrganization = useLeaveOrganization();
  const updateMemberRole = useUpdateMemberRole();
  const acceptOrReject = useAcceptOrRejectInvitation();
  const inviteMember = useInviteMember();
  const [editingRoleId, setEditingRoleId] = useState<number | null>(null);
  const [showAddMemberDialog, setShowAddMemberDialog] = useState(false);
  const [addMemberEmail, setAddMemberEmail] = useState('');
  const [addMemberRole, setAddMemberRole] = useState<'admin' | 'member' | 'viewer'>('member');
  const [searchingUser, setSearchingUser] = useState(false);
  const [foundUser, setFoundUser] = useState<any>(null);

  const handleLeave = async () => {
    if (!confirm('Are you sure you want to leave this organization?')) {
      return;
    }

    try {
      await leaveOrganization.mutateAsync({ organization_id: organizationId });
      toast.success('Left organization successfully');
      router.refresh();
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

  const handleSearchUser = async () => {
    if (!addMemberEmail.trim()) {
      toast.error('Please enter an email address');
      return;
    }

    setSearchingUser(true);
    try {
      // Search for user by email using the users API
      // Note: This endpoint returns wrapped response {status: "SUCCESS", data: {...}}
      const response = await apiClient.get('/users/', {
        params: {
          query: addMemberEmail.trim(),
          limit: 1,
        },
      });
      
      // Handle wrapped response
      const responseData = response.data;
      let users = [];
      
      if (responseData.status === 'SUCCESS' && responseData.data) {
        users = responseData.data.users || [];
      } else if (responseData.users) {
        // Fallback: direct response
        users = responseData.users;
      }
      
      if (users.length > 0) {
        const user = users[0];
        // Check if user is already a member
        const isAlreadyMember = members?.some(m => m.user_id === user.id);
        if (isAlreadyMember) {
          toast.error('User is already a member of this organization');
          setFoundUser(null);
        } else {
          setFoundUser(user);
        }
      } else {
        toast.error('User not found');
        setFoundUser(null);
      }
    } catch (error: any) {
      if (error.response?.status === 404 || error.response?.status === 400) {
        toast.error('User not found');
      } else {
        toast.error('Error searching for user');
      }
      setFoundUser(null);
    } finally {
      setSearchingUser(false);
    }
  };

  const handleInviteMember = async () => {
    if (!foundUser) {
      toast.error('Please search and select a user first');
      return;
    }

    try {
      await inviteMember.mutateAsync({
        organizationId,
        data: {
          user_id: foundUser.id,
          role: addMemberRole,
        },
      });
      setShowAddMemberDialog(false);
      setAddMemberEmail('');
      setAddMemberRole('member');
      setFoundUser(null);
      // Toast is shown by the service
    } catch (error) {
      // Error handled by service
    }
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
  const userRole = userMember?.role;
  const isAdmin = userRole === 'admin';
  const isMember = userRole === 'member' || isAdmin;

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
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Building2 className="w-5 h-5" />
            Organization Information
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <Label className="text-sm text-gray-500">Name</Label>
              <p className="font-medium">{organization.name}</p>
            </div>
            <div>
              <Label className="text-sm text-gray-500">Email</Label>
              <p className="font-medium">{organization.email}</p>
            </div>
            {organization.description && (
              <div className="md:col-span-2">
                <Label className="text-sm text-gray-500">Description</Label>
                <p className="font-medium">{organization.description}</p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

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
              {invitations.map((invitation) => {
                const userName = invitation.user
                  ? `${invitation.user.first_name || ''} ${invitation.user.last_name || ''}`.trim() || invitation.user.email
                  : 'Unknown User';
                return (
                  <div key={invitation.id} className="flex items-center justify-between p-4 border rounded-lg">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-semibold">
                        {userName.charAt(0).toUpperCase()}
                      </div>
                      <div>
                        <div className="font-medium">{userName}</div>
                        <div className="text-sm text-gray-500">
                          {invitation.user?.email}
                        </div>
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
                        onClick={() => handleInvitationAction(invitation.id, 'accept')}
                      >
                        <Check className="w-4 h-4 mr-1" />
                        Accept
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        className="text-red-600 hover:text-red-700 hover:bg-red-50"
                        onClick={() => handleInvitationAction(invitation.id, 'reject')}
                      >
                        <X className="w-4 h-4 mr-1" />
                        Reject
                      </Button>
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
          <CardTitle className="flex items-center gap-2">
            <Shield className="w-5 h-5" />
            Roles & Permissions
          </CardTitle>
          <CardDescription>
            Understand the different roles and their permissions in your organization
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="p-4 border rounded-lg bg-orange-50 dark:bg-orange-900/10">
              <div className="flex items-center gap-2 mb-2">
                <Badge className="bg-orange-500">Admin</Badge>
                <span className="font-semibold">Full Access</span>
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Can manage members, accept/reject invitations, update roles, and access all organization features.
              </p>
            </div>
            <div className="p-4 border rounded-lg bg-blue-50 dark:bg-blue-900/10">
              <div className="flex items-center gap-2 mb-2">
                <Badge className="bg-blue-500">Member</Badge>
                <span className="font-semibold">Standard Access</span>
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Can create and manage posts, view organization content, and collaborate with team members.
              </p>
            </div>
            <div className="p-4 border rounded-lg bg-gray-50 dark:bg-gray-800">
              <div className="flex items-center gap-2 mb-2">
                <Badge variant="outline">Viewer</Badge>
                <span className="font-semibold">Read-Only Access</span>
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Can view organization content and posts but cannot create or modify anything.
              </p>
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
              <CardDescription>
                Manage organization members and their roles
              </CardDescription>
            </div>
            {isAdmin && (
              <Button
                onClick={() => setShowAddMemberDialog(true)}
                size="sm"
                className="bg-orange-500 hover:bg-orange-600"
              >
                <UserPlus className="w-4 h-4 mr-2" />
                Add Member
              </Button>
            )}
          </div>
        </CardHeader>
        <CardContent>
          {!members || members.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No members found
            </div>
          ) : (
            <div className="space-y-3">
              {members.map((member) => {
                const userName = member.user
                  ? `${member.user.first_name || ''} ${member.user.last_name || ''}`.trim() || member.user.email
                  : 'Unknown User';
                const isCurrentUser = member.user_id === user?.id;
                const isEditing = editingRoleId === member.id;

                return (
                  <div key={member.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors">
                    <div className="flex items-center gap-3 flex-1">
                      <div className="w-12 h-12 rounded-full bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-semibold">
                        {userName.charAt(0).toUpperCase()}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <div className="font-medium">{userName}</div>
                          {isCurrentUser && (
                            <Badge variant="outline" className="text-xs">You</Badge>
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
                            onChange={(e) => {
                              const newRole = e.target.value as 'admin' | 'member' | 'viewer';
                              if (newRole !== member.role) {
                                handleRoleChange(member.id, newRole);
                              } else {
                                setEditingRoleId(null);
                              }
                            }}
                            onBlur={() => setEditingRoleId(null)}
                            className="px-3 py-1 border rounded-md text-sm font-medium bg-white dark:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-orange-500"
                            autoFocus
                          >
                            <option value="admin">Admin</option>
                            <option value="member">Member</option>
                            <option value="viewer">Viewer</option>
                          </select>
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => setEditingRoleId(null)}
                          >
                            <X className="w-4 h-4" />
                          </Button>
                        </div>
                      ) : (
                        <>
                          <Badge
                            variant={member.role === 'admin' ? 'default' : 'outline'}
                            className={member.role === 'admin' ? 'bg-orange-500' : ''}
                          >
                            {member.role.toUpperCase()}
                          </Badge>
                          {isAdmin && !isCurrentUser && (
                            <>
                              <Button
                                size="sm"
                                variant="ghost"
                                onClick={() => setEditingRoleId(member.id)}
                                title="Edit role"
                              >
                                <ChevronDown className="w-4 h-4" />
                              </Button>
                              <Button
                                size="sm"
                                variant="ghost"
                                className="text-red-600 hover:text-red-700 hover:bg-red-50"
                                onClick={() => handleRemoveMember(member.id, userName)}
                                title="Remove member"
                              >
                                <Trash2 className="w-4 h-4" />
                              </Button>
                            </>
                          )}
                        </>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Add Member Dialog */}
      {showAddMemberDialog && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <Card className="w-full max-w-md">
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  <UserPlus className="w-5 h-5" />
                  Add Member
                </CardTitle>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => {
                    setShowAddMemberDialog(false);
                    setAddMemberEmail('');
                    setAddMemberRole('member');
                    setFoundUser(null);
                  }}
                >
                  <X className="w-4 h-4" />
                </Button>
              </div>
              <CardDescription>
                Search for a user by email and invite them to join this organization
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="member-email">User Email</Label>
                <div className="flex gap-2">
                  <Input
                    id="member-email"
                    type="email"
                    value={addMemberEmail}
                    onChange={(e) => {
                      setAddMemberEmail(e.target.value);
                      setFoundUser(null);
                    }}
                    placeholder="user@example.com"
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && !searchingUser) {
                        handleSearchUser();
                      }
                    }}
                  />
                  <Button
                    onClick={handleSearchUser}
                    disabled={searchingUser || !addMemberEmail.trim()}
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
                  <Label htmlFor="member-role">Role</Label>
                  <select
                    id="member-role"
                    value={addMemberRole}
                    onChange={(e) => setAddMemberRole(e.target.value as 'admin' | 'member' | 'viewer')}
                    className="w-full px-3 py-2 border rounded-md bg-white dark:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-orange-500"
                  >
                    <option value="member">Member</option>
                    <option value="admin">Admin</option>
                    <option value="viewer">Viewer</option>
                  </select>
                </div>
              )}

              <div className="flex gap-2 pt-4">
                <Button
                  onClick={handleInviteMember}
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
                <Button
                  variant="outline"
                  onClick={() => {
                    setShowAddMemberDialog(false);
                    setAddMemberEmail('');
                    setAddMemberRole('member');
                    setFoundUser(null);
                  }}
                >
                  Cancel
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}

// Component to display pending request with organization details
function PendingRequestItem({ request, index }: { request: OrganizationMember; index: number }) {
  const { data: organization, isLoading } = useGetOrganization(request.organization_id, !!request.organization_id);

  if (isLoading) {
    return (
      <div className="p-5 border-2 border-yellow-200 dark:border-yellow-800 rounded-xl bg-white/50 dark:bg-gray-800/50 animate-pulse">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-xl bg-gray-200 dark:bg-gray-700"></div>
          <div className="flex-1 space-y-2">
            <div className="h-5 bg-gray-200 dark:bg-gray-700 rounded w-1/3"></div>
            <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/2"></div>
            <div className="h-3 bg-gray-200 dark:bg-gray-700 rounded w-1/4"></div>
          </div>
        </div>
      </div>
    );
  }

  if (!organization) {
    return (
      <div className="p-5 border-2 border-red-200 dark:border-red-800 rounded-xl bg-red-50/50 dark:bg-red-900/10">
        <p className="text-sm text-red-600 dark:text-red-400">
          Organization not found (ID: {request.organization_id})
        </p>
      </div>
    );
  }

  const orgInitials = organization.name
    .split(' ')
    .map(word => word[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);

  const requestDate = request.invited_at 
    ? new Date(request.invited_at)
    : null;
  const formattedDate = requestDate 
    ? requestDate.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
      })
    : 'Unknown date';
  const relativeTime = request.invited_at
    ? formatDistanceToNow(new Date(request.invited_at), { addSuffix: true })
    : '';

  return (
    <div 
      className="group p-5 border-2 border-yellow-200 dark:border-yellow-800 rounded-xl bg-white/70 dark:bg-gray-800/70 hover:bg-white dark:hover:bg-gray-800 hover:border-yellow-300 dark:hover:border-yellow-700 hover:shadow-lg transition-all duration-200"
      style={{ animationDelay: `${index * 100}ms` }}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-4 flex-1 min-w-0">
          <div className="relative flex-shrink-0">
            <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white font-bold text-xl shadow-lg">
              {orgInitials}
            </div>
            <div className="absolute -top-1 -right-1 w-6 h-6 rounded-full bg-yellow-500 border-2 border-white dark:border-gray-800 flex items-center justify-center shadow-md">
              <Clock className="w-3.5 h-3.5 text-white" />
            </div>
          </div>
          <div className="flex-1 min-w-0 space-y-2">
            <div className="flex items-start justify-between gap-2">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <Building2 className="w-4 h-4 text-orange-500 flex-shrink-0" />
                  <h3 className="font-bold text-lg text-gray-900 dark:text-white truncate">
                    {organization.name}
                  </h3>
                </div>
                <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 mb-2">
                  <Mail className="w-3.5 h-3.5 flex-shrink-0" />
                  <span className="truncate">{organization.email}</span>
                </div>
                {organization.description && (
                  <p className="text-sm text-gray-600 dark:text-gray-400 mt-2 line-clamp-2">
                    {organization.description}
                  </p>
                )}
              </div>
              <Badge variant="secondary" className="bg-yellow-500 text-white text-xs px-3 py-1 flex-shrink-0 h-fit">
                PENDING
              </Badge>
            </div>
            
            <div className="flex flex-wrap items-center gap-3 pt-2 border-t border-yellow-100 dark:border-yellow-900/50">
              <div className="flex items-center gap-2 text-sm">
                <div className="p-1.5 rounded-md bg-blue-50 dark:bg-blue-900/20">
                  <Clock className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
                </div>
                <div>
                  <div className="font-medium text-gray-900 dark:text-white text-xs">
                    Requested {relativeTime}
                  </div>
                  <div className="text-xs text-gray-500 dark:text-gray-400">
                    {formattedDate}
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Badge 
                  variant="outline" 
                  className={`text-xs ${
                    request.role === 'admin' 
                      ? 'border-orange-500 text-orange-600 dark:text-orange-400 bg-orange-50 dark:bg-orange-900/20' 
                      : request.role === 'member'
                      ? 'border-blue-500 text-blue-600 dark:text-blue-400 bg-blue-50 dark:bg-blue-900/20'
                      : 'border-gray-300 dark:border-gray-600'
                  }`}
                >
                  {request.role.toUpperCase()} ROLE
                </Badge>
              </div>
            </div>
          </div>
        </div>
        <div className="opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
          <ArrowRight className="w-5 h-5 text-gray-400" />
        </div>
      </div>
    </div>
  );
}
