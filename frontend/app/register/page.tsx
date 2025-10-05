'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/providers/auth-provider';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Textarea } from '@/components/ui/textarea';
import { toast } from 'sonner';
import { Building2, Users, Search, Check, ChevronDown, X } from 'lucide-react';
import { useGetOrganizations } from '@/services';
import { OrganizationSimple } from '@/types/organization';
import { useEffect, useRef, useMemo } from 'react';

export default function RegisterPage() {
  const [currentStep, setCurrentStep] = useState(1);
  const [formData, setFormData] = useState({
    username: '',
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    confirmPassword: '',
    phone_number: '',
  });
  const [organizationOption, setOrganizationOption] = useState<'none' | 'create' | 'join'>('none');
  const [organizationData, setOrganizationData] = useState({
    organization_id: '',
    organization_name: '',
    organization_email: '',
    organization_description: '',
  });
  const [organizationSearch, setOrganizationSearch] = useState('');
  const [selectedOrganization, setSelectedOrganization] = useState<OrganizationSimple | null>(null);
  const [showOrgDropdown, setShowOrgDropdown] = useState(false);
  const orgDropdownRef = useRef<HTMLDivElement>(null);
  const [isLoading, setIsLoading] = useState(false);
  const { register } = useAuth();
  const router = useRouter();

  // Debounced search for organizations
  const { data: organizationsData, isLoading: searchingOrgs, error: orgError } = useGetOrganizations({
    search: organizationSearch || undefined,
    limit: 10,
    is_active: true,
  });

  const organizations = useMemo(() => organizationsData?.organizations || [], [organizationsData]);

  // Debug: Log organization data
  useEffect(() => {
    if (organizationsData) {
      console.log('Organizations data:', organizationsData);
      console.log('Organizations array:', organizations);
    }
    if (orgError) {
      console.error('Organization fetch error:', orgError);
    }
  }, [organizationsData, organizations, orgError]);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (orgDropdownRef.current && !orgDropdownRef.current.contains(event.target as Node)) {
        setShowOrgDropdown(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Reset when switching organization option
  useEffect(() => {
    if (organizationOption !== 'join') {
      setOrganizationSearch('');
      setSelectedOrganization(null);
      setShowOrgDropdown(false);
    }
  }, [organizationOption]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
      // Automatically set username to email
      ...(name === 'email' && { username: value })
    }));
  };

  const handleNextStep = () => {
    // Validate step 1 fields
    if (!formData.first_name || !formData.last_name || !formData.email || !formData.password) {
      toast.error('Please fill in all required fields');
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      toast.error('Passwords do not match');
      return;
    }

    if (formData.password.length < 8) {
      toast.error('Password must be at least 8 characters');
      return;
    }

    setCurrentStep(2);
  };

  const handleBackStep = () => {
    setCurrentStep(1);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.first_name || !formData.last_name || !formData.email || !formData.password) {
      toast.error('Please fill in all required fields');
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      toast.error('Passwords do not match');
      return;
    }

    // Validate organization data if option is selected
    if (organizationOption === 'create') {
      if (!organizationData.organization_name || !organizationData.organization_email) {
        toast.error('Please fill in organization name and email');
        return;
      }
    } else if (organizationOption === 'join') {
      if (!selectedOrganization) {
        toast.error('Please select an organization');
        return;
      }
    }

    setIsLoading(true);

    try {
      const registerData: any = {
        username: formData.email, // Use email as username
        first_name: formData.first_name,
        last_name: formData.last_name,
        email: formData.email,
        password: formData.password,
        phone_number: formData.phone_number || undefined,
      };

      // Add organization data if option is selected
      if (organizationOption === 'create') {
        registerData.organization = {
          action: 'create',
          organization_name: organizationData.organization_name,
          organization_email: organizationData.organization_email,
          organization_description: organizationData.organization_description || undefined,
        };
      } else if (organizationOption === 'join') {
        registerData.organization = {
          action: 'join',
          organization_id: selectedOrganization!.id,
        };
      }

      await register(registerData);
      router.push('/dashboard');
    } catch (error) {
      // Error is handled by the auth provider (toast message)
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-orange-50 via-amber-50 to-yellow-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 p-4">
      <div className="w-full max-w-2xl">
        <Card className="backdrop-blur-xl bg-white/90 dark:bg-gray-900/90 shadow-2xl border-0">
          <CardHeader className="space-y-1 text-center pb-6">
            <div className="mx-auto w-12 h-12 bg-gradient-to-br from-orange-500 to-red-500 rounded-xl flex items-center justify-center text-xl mb-3">
              🚀
            </div>
            <CardTitle className="text-2xl font-bold text-gray-900 dark:text-white">
              Create account
            </CardTitle>
            <CardDescription className="text-gray-600 dark:text-gray-300">
              Start your social media automation journey
            </CardDescription>

            {/* Progress Steps */}
            <div className="mt-6 flex items-center justify-center gap-4">
              <div className="flex items-center gap-2">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-semibold transition-colors ${currentStep >= 1
                    ? 'bg-orange-500 text-white'
                    : 'bg-gray-200 dark:bg-gray-700 text-gray-500'
                  }`}>
                  {currentStep > 1 ? '✓' : '1'}
                </div>
                <span className={`text-sm font-medium ${currentStep >= 1
                    ? 'text-orange-600 dark:text-orange-400'
                    : 'text-gray-500'
                  }`}>
                  Personal Info
                </span>
              </div>
              <div className={`h-0.5 w-12 ${currentStep >= 2
                  ? 'bg-orange-500'
                  : 'bg-gray-200 dark:bg-gray-700'
                }`} />
              <div className="flex items-center gap-2">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-semibold transition-colors ${currentStep >= 2
                    ? 'bg-orange-500 text-white'
                    : 'bg-gray-200 dark:bg-gray-700 text-gray-500'
                  }`}>
                  2
                </div>
                <span className={`text-sm font-medium ${currentStep >= 2
                    ? 'text-orange-600 dark:text-orange-400'
                    : 'text-gray-500'
                  }`}>
                  Organization
                </span>
              </div>
            </div>
          </CardHeader>

          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Step 1: Personal Information */}
              {currentStep === 1 && (
                <div className="space-y-4 animate-in fade-in-0 slide-in-from-left-4 duration-300">
                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                      Personal Information
                    </h3>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      Tell us about yourself
                    </p>
                  </div>

                  {/* Row 1: Email (full width) */}
                  <div className="space-y-1">
                    <Label htmlFor="email" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                      Email
                    </Label>
                    <Input
                      id="email"
                      name="email"
                      type="email"
                      placeholder="Enter email"
                      value={formData.email}
                      onChange={handleChange}
                      required
                      className="h-10 bg-white/50 dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                    />
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                      Your email will be used as your username
                    </p>
                  </div>

                  {/* Row 2: First and Last Name */}
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-1">
                      <Label htmlFor="first_name" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                        First Name
                      </Label>
                      <Input
                        id="first_name"
                        name="first_name"
                        type="text"
                        placeholder="First name"
                        value={formData.first_name}
                        onChange={handleChange}
                        required
                        className="h-10 bg-white/50 dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                      />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="last_name" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                        Last Name
                      </Label>
                      <Input
                        id="last_name"
                        name="last_name"
                        type="text"
                        placeholder="Last name"
                        value={formData.last_name}
                        onChange={handleChange}
                        required
                        className="h-10 bg-white/50 dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                      />
                    </div>
                  </div>

                  {/* Row 3: Phone and Password */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="space-y-1">
                      <Label htmlFor="phone_number" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                        Phone <span className="text-gray-400">(optional)</span>
                      </Label>
                      <Input
                        id="phone_number"
                        name="phone_number"
                        type="tel"
                        placeholder="Phone number"
                        value={formData.phone_number}
                        onChange={handleChange}
                        className="h-10 bg-white/50 dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                      />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="password" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                        Password
                      </Label>
                      <Input
                        id="password"
                        name="password"
                        type="password"
                        placeholder="Create password"
                        value={formData.password}
                        onChange={handleChange}
                        required
                        className="h-10 bg-white/50 dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                      />
                    </div>
                  </div>

                  {/* Row 4: Confirm Password */}
                  <div className="space-y-1">
                    <Label htmlFor="confirmPassword" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                      Confirm Password
                    </Label>
                    <Input
                      id="confirmPassword"
                      name="confirmPassword"
                      type="password"
                      placeholder="Confirm your password"
                      value={formData.confirmPassword}
                      onChange={handleChange}
                      required
                      className="h-10 bg-white/50 dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                    />
                  </div>

                  {/* Next Button */}
                  <Button
                    type="button"
                    onClick={handleNextStep}
                    className="w-full h-11 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white font-semibold rounded-lg shadow-lg hover:shadow-xl transition-all duration-200 mt-6"
                  >
                    Continue to Organization
                  </Button>
                </div>
              )}

              {/* Step 2: Organization */}
              {currentStep === 2 && (
                <div className="space-y-4 animate-in fade-in-0 slide-in-from-right-4 duration-300">
                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                      Organization Setup
                    </h3>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      Join an existing organization or create a new one (optional)
                    </p>
                  </div>

                  {/* Organization Section */}
                  <div className="space-y-4">
                    <Label className="text-sm font-semibold text-gray-700 dark:text-gray-300 block">
                      Organization <span className="text-gray-400 font-normal">(optional)</span>
                    </Label>
                    <div className="space-y-3">
                      <div className="flex gap-2">
                        <Button
                          type="button"
                          variant={organizationOption === 'none' ? 'default' : 'outline'}
                          size="sm"
                          onClick={() => setOrganizationOption('none')}
                          className="flex-1"
                        >
                          Skip
                        </Button>
                        <Button
                          type="button"
                          variant={organizationOption === 'create' ? 'default' : 'outline'}
                          size="sm"
                          onClick={() => setOrganizationOption('create')}
                          className="flex-1"
                        >
                          <Building2 className="w-4 h-4 mr-2" />
                          Create New
                        </Button>
                        <Button
                          type="button"
                          variant={organizationOption === 'join' ? 'default' : 'outline'}
                          size="sm"
                          onClick={() => setOrganizationOption('join')}
                          className="flex-1"
                        >
                          <Users className="w-4 h-4 mr-2" />
                          Join Existing
                        </Button>
                      </div>

                      {/* Create Organization Form */}
                      {organizationOption === 'create' && (
                        <div className="space-y-3 p-4 bg-gray-50 dark:bg-gray-800/50 rounded-lg border border-gray-200 dark:border-gray-700">
                          <div className="space-y-1">
                            <Label htmlFor="organization_name" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                              Organization Name <span className="text-red-500">*</span>
                            </Label>
                            <Input
                              id="organization_name"
                              type="text"
                              placeholder="Acme Inc."
                              value={organizationData.organization_name}
                              onChange={(e) => setOrganizationData({ ...organizationData, organization_name: e.target.value })}
                              required
                              className="h-10 bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                            />
                          </div>
                          <div className="space-y-1">
                            <Label htmlFor="organization_email" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                              Organization Email <span className="text-red-500">*</span>
                            </Label>
                            <Input
                              id="organization_email"
                              type="email"
                              placeholder="contact@acme.com"
                              value={organizationData.organization_email}
                              onChange={(e) => setOrganizationData({ ...organizationData, organization_email: e.target.value })}
                              required
                              className="h-10 bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                            />
                          </div>
                          <div className="space-y-1">
                            <Label htmlFor="organization_description" className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                              Description <span className="text-gray-400">(optional)</span>
                            </Label>
                            <Textarea
                              id="organization_description"
                              placeholder="A brief description of your organization..."
                              value={organizationData.organization_description}
                              onChange={(e) => setOrganizationData({ ...organizationData, organization_description: e.target.value })}
                              rows={3}
                              maxLength={1000}
                              className="bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                            />
                          </div>
                          <p className="text-xs text-gray-500 dark:text-gray-400">
                            You will be set as an admin of the organization
                          </p>
                        </div>
                      )}

                      {/* Join Organization Form */}
                      {organizationOption === 'join' && (
                        <div className="space-y-3 p-4 bg-gray-50 dark:bg-gray-800/50 rounded-lg border border-gray-200 dark:border-gray-700">
                          <div className="space-y-1 relative" ref={orgDropdownRef}>
                            <Label className="text-sm text-gray-700 dark:text-gray-300 font-medium">
                              Search Organization <span className="text-red-500">*</span>
                            </Label>
                            <div className="relative">
                              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                              <Input
                                type="text"
                                placeholder="Search by organization name..."
                                value={selectedOrganization ? selectedOrganization.name : organizationSearch}
                                onChange={(e) => {
                                  setOrganizationSearch(e.target.value);
                                  setSelectedOrganization(null);
                                  setShowOrgDropdown(true);
                                }}
                                onFocus={() => setShowOrgDropdown(true)}
                                className="h-10 pl-10 pr-10 bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-700 focus:border-orange-500 dark:focus:border-orange-400"
                              />
                              {selectedOrganization && (
                                <button
                                  type="button"
                                  onClick={() => {
                                    setSelectedOrganization(null);
                                    setOrganizationSearch('');
                                  }}
                                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
                                >
                                  <X className="w-4 h-4" />
                                </button>
                              )}
                              {!selectedOrganization && (
                                <ChevronDown className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                              )}
                            </div>

                            {/* Dropdown Results */}
                            {showOrgDropdown && organizationSearch && (
                              <div className="absolute z-50 w-full mt-1 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg max-h-60 overflow-auto">
                                {searchingOrgs ? (
                                  <div className="p-4 text-center text-sm text-gray-500">
                                    Searching...
                                  </div>
                                ) : organizations.length === 0 ? (
                                  <div className="p-4 text-center text-sm text-gray-500">
                                    No organizations found
                                  </div>
                                ) : (
                                  organizations.map((org) => (
                                    <button
                                      key={org.id}
                                      type="button"
                                      onClick={() => {
                                        setSelectedOrganization(org);
                                        setOrganizationSearch(org.name);
                                        setShowOrgDropdown(false);
                                      }}
                                      className="w-full px-4 py-3 text-left hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors border-b border-gray-100 dark:border-gray-800 last:border-0"
                                    >
                                      <div className="flex items-center justify-between">
                                        <div className="flex-1 min-w-0">
                                          <div className="font-medium text-gray-900 dark:text-white truncate">
                                            {org.name}
                                          </div>
                                        </div>
                                        {selectedOrganization?.id === org.id && (
                                          <Check className="w-4 h-4 text-orange-500 ml-2 flex-shrink-0" />
                                        )}
                                      </div>
                                    </button>
                                  ))
                                )}
                              </div>
                            )}

                            {selectedOrganization && (
                              <div className="mt-2 p-3 bg-orange-50 dark:bg-orange-900/20 border border-orange-200 dark:border-orange-800 rounded-lg">
                                <div className="flex items-center gap-2">
                                  <Building2 className="w-4 h-4 text-orange-500" />
                                  <div className="flex-1">
                                    <div className="font-medium text-sm text-gray-900 dark:text-white">
                                      {selectedOrganization.name}
                                    </div>
                                  </div>
                                </div>
                              </div>
                            )}

                            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                              You will join as a member (pending admin approval)
                            </p>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Action Buttons */}
                  <div className="flex gap-4 pt-4">
                    <Button
                      type="button"
                      variant="outline"
                      onClick={handleBackStep}
                      className="flex-1"
                    >
                      Back
                    </Button>
                    <Button
                      type="submit"
                      disabled={isLoading}
                      className="flex-1 h-11 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white font-semibold rounded-lg shadow-lg hover:shadow-xl transition-all duration-200"
                    >
                      {isLoading ? (
                        <div className="flex items-center gap-2">
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                          Creating account...
                        </div>
                      ) : (
                        'Create account'
                      )}
                    </Button>
                  </div>
                </div>
              )}
            </form>

            <div className="mt-6 text-center">
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Already have an account?{' '}
                <Link
                  href="/login"
                  className="font-semibold text-orange-600 dark:text-orange-400 hover:text-orange-700 dark:hover:text-orange-300 transition-colors"
                >
                  Sign in
                </Link>
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
