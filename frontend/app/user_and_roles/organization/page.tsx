'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Building2, Mail, FileText, Plus, Loader2, X, Sparkles, ArrowRight, Users } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { useGetUserOrganizations, useGetUserPendingRequests, useCreateOrganization } from '@/services';
import { Organization, OrganizationMember } from '@/types/organization';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { toast } from 'sonner';
import { formatDistanceToNow } from 'date-fns';
import Link from 'next/link';

export default function OrganizationPage() {
  const router = useRouter();
  const { data: userOrganizations, isLoading: orgsLoading } = useGetUserOrganizations();
  const { data: pendingRequests, isLoading: pendingLoading } = useGetUserPendingRequests();
  const createOrganization = useCreateOrganization();
  
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    description: '',
  });
  const [errors, setErrors] = useState<Record<string, string>>({});

  const isLoading = orgsLoading || pendingLoading;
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
      
      setFormData({ name: '', email: '', description: '' });
      setErrors({});
      setShowCreateForm(false);
      
      router.push(`/user_and_roles/users?orgId=${organization.id}`);
    } catch (error) {
      // Error handled by the service
    }
  };

  if (isLoading) {
    return <PageLoadingSkeleton />;
  }

  // If user has organizations, redirect to users page
  if (safeUserOrganizations.length > 0) {
    router.replace(`/user_and_roles/users?orgId=${safeUserOrganizations[0].id}`);
    return <PageLoadingSkeleton />;
  }

  const hasPendingRequests = safePendingRequests.length > 0;

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-amber-50 to-yellow-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 p-6">
      <div className="max-w-5xl mx-auto space-y-8">
        {/* Hero Header */}
        <div className="text-center space-y-4">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-gradient-to-br from-orange-500 to-red-500 shadow-lg mb-4">
            <Building2 className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent">
            Create Organization
          </h1>
          <p className="text-lg text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            Set up your organization to start collaborating with your team
          </p>
        </div>

        {/* Pending Join Requests */}
        {hasPendingRequests && (
          <Card className="border-2 border-yellow-200 dark:border-yellow-800">
            <CardHeader>
              <CardTitle>Pending Join Requests</CardTitle>
              <CardDescription>
                {safePendingRequests.length} {safePendingRequests.length === 1 ? 'request' : 'requests'} awaiting approval
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {safePendingRequests.map((request) => (
                  <div key={request.id} className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <div className="font-medium">Organization #{request.organization_id}</div>
                      <div className="text-sm text-gray-500">
                        Requested {request.invited_at && formatDistanceToNow(new Date(request.invited_at), { addSuffix: true })}
                      </div>
                    </div>
                    <Badge variant="secondary">Pending</Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Create Organization Form */}
        <Card>
          {!showCreateForm ? (
            <>
              <CardHeader>
                <CardTitle>Get Started</CardTitle>
                <CardDescription>
                  Create your organization and start collaborating with your team
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button
                  onClick={() => setShowCreateForm(true)}
                  size="lg"
                  className="w-full bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600"
                >
                  <Plus className="w-5 h-5 mr-2" />
                  Create New Organization
                  <ArrowRight className="w-5 h-5 ml-2" />
                </Button>
              </CardContent>
            </>
          ) : (
            <>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Create New Organization</CardTitle>
                    <CardDescription>
                      Fill in the details below to set up your organization
                    </CardDescription>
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
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-6">
                  <div className="space-y-4">
                    <div className="space-y-2">
                      <Label htmlFor="name">
                        Organization Name <span className="text-red-500">*</span>
                      </Label>
                      <Input
                        id="name"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        placeholder="e.g., Acme Inc."
                        className={errors.name ? 'border-red-500' : ''}
                      />
                      {errors.name && (
                        <p className="text-sm text-red-500">{errors.name}</p>
                      )}
                    </div>

                    <div className="space-y-2">
                      <Label htmlFor="email">
                        Email Address <span className="text-red-500">*</span>
                      </Label>
                      <Input
                        id="email"
                        type="email"
                        value={formData.email}
                        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                        placeholder="contact@yourorganization.com"
                        className={errors.email ? 'border-red-500' : ''}
                      />
                      {errors.email && (
                        <p className="text-sm text-red-500">{errors.email}</p>
                      )}
                    </div>

                    <div className="space-y-2">
                      <Label htmlFor="description">
                        Description <span className="text-gray-400 text-xs">(optional)</span>
                      </Label>
                      <Textarea
                        id="description"
                        value={formData.description}
                        onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                        placeholder="Tell us about your organization..."
                        rows={4}
                      />
                    </div>
                  </div>

                  <div className="flex gap-4 pt-4">
                    <Button
                      type="submit"
                      size="lg"
                      disabled={createOrganization.isPending}
                      className="flex-1 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600"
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
    </div>
  );
}

