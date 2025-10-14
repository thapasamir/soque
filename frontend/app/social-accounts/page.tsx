'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/providers/auth-provider';
import { useProtectedRoute } from '@/hooks/use-protected-route';
import {
  useGetUserSocialAccounts,
  useGetSocialAccountSummary,
  useDisconnectSocialAccount,
  useRefreshAccountToken,
  useInitiateOAuth,
} from '@/services';
import { 
  SocialPlatform, 
} from '@/types/social-account';
import { AVAILABLE_PLATFORMS } from '@/constants/social-platforms';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  Link as LinkIcon, 
  Users, 
  CheckCircle, 
  Clock, 
  Unlink, 
  TrendingUp,
  AlertCircle,
  Sparkles,
  ArrowRight,
  RefreshCw,
  Shield,
  Zap
} from 'lucide-react';
import { toast } from 'sonner';
import { PlatformIcon } from '@/components/common/platform-icon';
import { SpinnerLoading } from '@/components/common/loading-skeleton';
import { formatDistanceToNow } from 'date-fns';

export default function SocialAccountsPage() {
  const { user } = useAuth();
  const router = useRouter();
  const { isLoading: authLoading } = useProtectedRoute();
  const [connectingPlatform, setConnectingPlatform] = useState<SocialPlatform | null>(null);

  // Use React Query hooks
  const { data: accounts = [], isLoading: accountsLoading, refetch: refetchAccounts } = useGetUserSocialAccounts();
  const { data: summary, isLoading: summaryLoading } = useGetSocialAccountSummary();
  const disconnectMutation = useDisconnectSocialAccount();
  const refreshTokenMutation = useRefreshAccountToken();
  const initiateOAuthMutation = useInitiateOAuth();

  const handleConnectPlatform = async (platform: SocialPlatform) => {
    try {
      // Check if user already has an account for this platform
      const existingAccount = accounts.find(account => account.platform === platform);
      if (existingAccount) {
        toast.error(`You already have a ${platform} account connected`);
        return;
      }

      setConnectingPlatform(platform);
      
      // Initiate OAuth flow using mutation
      const platformCallbackPath = platform === SocialPlatform.FACEBOOK 
        ? '/social-accounts/callback/facebook'
        : platform === SocialPlatform.INSTAGRAM
        ? '/social-accounts/callback/instagram'
        : platform === SocialPlatform.TWITTER
        ? '/social-accounts/callback/twitter'
        : '/social-accounts/callback';
      
      const oauthResponse = await initiateOAuthMutation.mutateAsync({
        platform,
        redirect_uri: `${window.location.origin}${platformCallbackPath}`,
      });

      // Redirect to OAuth URL
      window.location.href = oauthResponse.authorization_url;
    } catch (error) {
      console.error('Failed to connect platform:', error);
    } finally {
      setConnectingPlatform(null);
    }
  };

  const handleDisconnectAccount = async (accountId: number, platformName: string) => {
    if (!confirm(`Are you sure you want to disconnect your ${platformName} account?`)) {
      return;
    }

    try {
      await disconnectMutation.mutateAsync(accountId);
    } catch (error) {
      console.error('Failed to disconnect account:', error);
    }
  };

  const handleRefreshToken = async (accountId: number) => {
    try {
      await refreshTokenMutation.mutateAsync(accountId);
    } catch (error) {
      console.error('Failed to refresh token:', error);
    }
  };

  const getConnectedPlatforms = () => {
    return accounts.map(account => account.platform);
  };

  if (authLoading || accountsLoading || summaryLoading) {
    return <SpinnerLoading message="Loading your social accounts..." />;
  }

  const connectedPlatforms = getConnectedPlatforms();
  const totalConnected = connectedPlatforms.length;
  const totalAvailable = AVAILABLE_PLATFORMS.length;

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-amber-50 to-yellow-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 p-6">
      <div className="max-w-7xl mx-auto space-y-8">
        {/* Hero Header */}
        <div className="text-center space-y-4 animate-in fade-in-0 slide-in-from-top-4 duration-500">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-gradient-to-br from-orange-500 to-red-500 shadow-lg mb-4">
            <LinkIcon size={32} className="text-white" />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent">
            Social Accounts
          </h1>
          <p className="text-lg text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            Connect your social media platforms and manage them all in one place
          </p>
        </div>

        {/* Summary Cards */}
        {summary && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 animate-in fade-in-0 slide-in-from-bottom-4 duration-500 delay-100">
            <Card className="bg-gradient-to-br from-white to-orange-50/50 dark:from-gray-900 dark:to-orange-900/10 border-0 shadow-xl hover:shadow-2xl transition-all duration-300">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-sm font-semibold text-gray-600 dark:text-gray-400">Total Accounts</CardTitle>
                  <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30">
                    <LinkIcon size={16} className="text-orange-600 dark:text-orange-400" />
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-4xl font-bold text-orange-600 dark:text-orange-400 mb-1">
                  {summary.total_accounts}
                </div>
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  {totalConnected} of {totalAvailable} platforms
                </p>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-br from-white to-green-50/50 dark:from-gray-900 dark:to-green-900/10 border-0 shadow-xl hover:shadow-2xl transition-all duration-300">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-sm font-semibold text-gray-600 dark:text-gray-400">Active</CardTitle>
                  <div className="p-2 rounded-lg bg-green-100 dark:bg-green-900/30">
                    <CheckCircle size={16} className="text-green-600 dark:text-green-400" />
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-4xl font-bold text-green-600 dark:text-green-400 mb-1">
                  {summary.platforms.reduce((sum, p) => sum + p.active_accounts, 0)}
                </div>
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  Working perfectly
                </p>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-br from-white to-blue-50/50 dark:from-gray-900 dark:to-blue-900/10 border-0 shadow-xl hover:shadow-2xl transition-all duration-300">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-sm font-semibold text-gray-600 dark:text-gray-400">Platforms</CardTitle>
                  <div className="p-2 rounded-lg bg-blue-100 dark:bg-blue-900/30">
                    <TrendingUp size={16} className="text-blue-600 dark:text-blue-400" />
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-4xl font-bold text-blue-600 dark:text-blue-400 mb-1">
                  {summary.platforms.length}
                </div>
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  Different platforms
                </p>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-br from-white to-red-50/50 dark:from-gray-900 dark:to-red-900/10 border-0 shadow-xl hover:shadow-2xl transition-all duration-300">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-sm font-semibold text-gray-600 dark:text-gray-400">Issues</CardTitle>
                  <div className="p-2 rounded-lg bg-red-100 dark:bg-red-900/30">
                    <AlertCircle size={16} className="text-red-600 dark:text-red-400" />
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-4xl font-bold text-red-600 dark:text-red-400 mb-1">
                  {summary.platforms.reduce((sum, p) => sum + p.error_accounts, 0)}
                </div>
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  Need attention
                </p>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Social Media Platforms */}
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                Connect Platforms
              </h2>
              <p className="text-gray-600 dark:text-gray-400 mt-1">
                Link your social media accounts to start publishing
              </p>
            </div>
            {totalConnected > 0 && (
              <Badge className="bg-gradient-to-r from-orange-500 to-red-500 text-white px-4 py-1.5 text-sm">
                {totalConnected} Connected
              </Badge>
            )}
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {AVAILABLE_PLATFORMS.map((platform) => {
              const isConnected = connectedPlatforms.includes(platform.id);
              const connectedAccount = accounts.find(acc => acc.platform === platform.id);
              const isConnecting = connectingPlatform === platform.id;
              
              return (
                <Card 
                  key={platform.id} 
                  className={`group relative overflow-hidden bg-gradient-to-br from-white to-gray-50/50 dark:from-gray-900 dark:to-gray-800/50 border-2 transition-all duration-300 hover:shadow-2xl ${
                    isConnected 
                      ? 'border-green-200 dark:border-green-800 hover:border-green-300 dark:hover:border-green-700' 
                      : 'border-gray-200 dark:border-gray-700 hover:border-orange-300 dark:hover:border-orange-700'
                  }`}
                >
                  {/* Status Indicator */}
                  {isConnected && (
                    <div className="absolute top-4 right-4 z-10">
                      <div className="relative">
                        <div className="absolute inset-0 bg-green-500 rounded-full animate-ping opacity-75"></div>
                        <div className="relative bg-green-500 rounded-full p-1.5">
                          <CheckCircle size={12} className="text-white" />
                        </div>
                      </div>
                    </div>
                  )}

                  <CardHeader className="pb-4">
                    <div className="flex items-start justify-between">
                      <div className="flex items-center space-x-4 flex-1">
                        <div className={`p-3 rounded-xl shadow-lg ${isConnected ? 'bg-green-100 dark:bg-green-900/30' : 'bg-gray-100 dark:bg-gray-800'}`}>
                          <PlatformIcon platform={platform.icon} />
                        </div>
                        <div className="flex-1 min-w-0">
                          <CardTitle className="text-xl font-bold text-gray-900 dark:text-white mb-1">
                            {platform.name}
                          </CardTitle>
                          <CardDescription className="text-sm text-gray-600 dark:text-gray-400 line-clamp-2">
                            {platform.description}
                          </CardDescription>
                        </div>
                      </div>
                    </div>
                  </CardHeader>
                  
                  <CardContent className="space-y-5">
                    {/* Connected Account Info */}
                    {isConnected && connectedAccount && (
                      <div className="bg-gradient-to-r from-green-50 via-emerald-50 to-teal-50 dark:from-green-900/20 dark:via-emerald-900/20 dark:to-teal-900/20 rounded-xl p-4 border-l-4 border-green-500 shadow-sm">
                        <div className="flex items-center space-x-3 mb-3">
                          {connectedAccount.account_metadata?.profile_info?.profile_picture_url ? (
                            <img
                              src={connectedAccount.account_metadata.profile_info.profile_picture_url}
                              alt={connectedAccount.display_name || connectedAccount.username}
                              className="w-14 h-14 rounded-full border-3 border-white shadow-lg ring-2 ring-green-200 dark:ring-green-800"
                              onError={(e) => {
                                e.currentTarget.style.display = 'none';
                                const fallback = e.currentTarget.nextElementSibling as HTMLElement;
                                if (fallback) fallback.style.display = 'flex';
                              }}
                            />
                          ) : null}
                          <div 
                            className={`w-14 h-14 rounded-full bg-gradient-to-br from-gray-300 to-gray-400 dark:from-gray-600 dark:to-gray-700 flex items-center justify-center border-3 border-white shadow-lg ring-2 ring-green-200 dark:ring-green-800 ${
                              connectedAccount.account_metadata?.profile_info?.profile_picture_url ? 'hidden' : 'flex'
                            }`}
                          >
                            <Users size={20} className="text-white" />
                          </div>
                          
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center space-x-2 mb-1">
                              <p className="font-bold text-gray-900 dark:text-white truncate text-base">
                                {connectedAccount.display_name || connectedAccount.username}
                              </p>
                              {connectedAccount.account_metadata?.profile_info?.verified && (
                                <Shield size={16} className="text-blue-500 flex-shrink-0" />
                              )}
                            </div>
                            <p className="text-sm text-gray-600 dark:text-gray-400 truncate">
                              @{connectedAccount.username}
                            </p>
                            {connectedAccount.account_metadata?.business_info?.category && (
                              <Badge variant="outline" className="mt-1 text-xs border-emerald-300 text-emerald-700 dark:border-emerald-700 dark:text-emerald-300">
                                {connectedAccount.account_metadata.business_info.category}
                              </Badge>
                            )}
                          </div>
                        </div>

                        {/* Stats */}
                        <div className="grid grid-cols-2 gap-3 pt-3 border-t border-green-200 dark:border-green-800">
                          {(connectedAccount.account_metadata?.statistics?.follower_count || connectedAccount.account_metadata?.statistics?.fan_count) && (
                            <div className="flex items-center space-x-2">
                              <div className="p-1.5 rounded-lg bg-green-100 dark:bg-green-900/30">
                                <Users size={12} className="text-green-600 dark:text-green-400" />
                              </div>
                              <div>
                                <p className="text-xs text-gray-500 dark:text-gray-400">
                                  {platform.id === 'facebook' ? 'Likes' : 'Followers'}
                                </p>
                                <p className="text-sm font-bold text-gray-900 dark:text-white">
                                  {(connectedAccount.account_metadata.statistics.follower_count || connectedAccount.account_metadata.statistics.fan_count || 0).toLocaleString()}
                                </p>
                              </div>
                            </div>
                          )}
                          
                          <div className="flex items-center space-x-2">
                            <div className="p-1.5 rounded-lg bg-blue-100 dark:bg-blue-900/30">
                              <Clock size={12} className="text-blue-600 dark:text-blue-400" />
                            </div>
                            <div>
                              <p className="text-xs text-gray-500 dark:text-gray-400">Connected</p>
                              <p className="text-sm font-bold text-gray-900 dark:text-white">
                                {formatDistanceToNow(new Date(connectedAccount.created_at), { addSuffix: true })}
                              </p>
                            </div>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Features */}
                    <div>
                      <div className="flex items-center space-x-2 mb-3">
                        <Zap size={14} className="text-orange-500" />
                        <h4 className="font-semibold text-gray-900 dark:text-white text-sm">Features:</h4>
                      </div>
                      <div className="grid grid-cols-2 gap-2">
                        {platform.features.map((feature, index) => (
                          <div key={index} className="flex items-center text-xs text-gray-600 dark:text-gray-400 bg-gray-50 dark:bg-gray-800/50 rounded-lg p-2">
                            <CheckCircle size={12} className="text-green-500 mr-2 flex-shrink-0" />
                            <span className="truncate">{feature}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Action Buttons */}
                    {isConnected && connectedAccount ? (
                      <div className="flex space-x-2 pt-2 border-t border-gray-200 dark:border-gray-700">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleRefreshToken(connectedAccount.id)}
                          disabled={refreshTokenMutation.isPending}
                          className="flex-1 hover:bg-blue-50 dark:hover:bg-blue-900/20 hover:border-blue-300 dark:hover:border-blue-700"
                        >
                          {refreshTokenMutation.isPending ? (
                            <>
                              <RefreshCw size={14} className="mr-2 animate-spin" />
                              Refreshing...
                            </>
                          ) : (
                            <>
                              <RefreshCw size={14} className="mr-2" />
                              Refresh
                            </>
                          )}
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleDisconnectAccount(connectedAccount.id, platform.name)}
                          disabled={disconnectMutation.isPending}
                          className="flex-1 text-red-600 hover:text-red-700 hover:bg-red-50 dark:hover:bg-red-900/20 hover:border-red-300 dark:hover:border-red-700"
                        >
                          {disconnectMutation.isPending ? (
                            <>
                              <Unlink size={14} className="mr-2 animate-spin" />
                              Disconnecting...
                            </>
                          ) : (
                            <>
                              <Unlink size={14} className="mr-2" />
                              Disconnect
                            </>
                          )}
                        </Button>
                      </div>
                    ) : (
                      <Button
                        className={`w-full ${platform.color} text-white hover:opacity-90 shadow-lg hover:shadow-xl transition-all duration-200 group-hover:scale-[1.02]`}
                        onClick={() => handleConnectPlatform(platform.id)}
                        disabled={isConnecting || initiateOAuthMutation.isPending}
                        size="lg"
                      >
                        {isConnecting ? (
                          <div className="flex items-center gap-2">
                            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                            Connecting...
                          </div>
                        ) : (
                          <>
                            <LinkIcon size={18} className="mr-2" />
                            Connect {platform.name}
                            <ArrowRight size={16} className="ml-2 group-hover:translate-x-1 transition-transform" />
                          </>
                        )}
                      </Button>
                    )}
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>

        {/* Empty State - No accounts connected */}
        {totalConnected === 0 && (
          <Card className="bg-gradient-to-br from-white to-orange-50/30 dark:from-gray-900 dark:to-orange-900/10 border-2 border-dashed border-orange-200 dark:border-orange-800">
            <CardContent className="py-12 text-center">
              <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gradient-to-br from-orange-100 to-red-100 dark:from-orange-900/30 dark:to-red-900/30 mb-4">
                <Sparkles size={32} className="text-orange-500" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-2">
                Get Started with Social Media
              </h3>
              <p className="text-gray-600 dark:text-gray-400 mb-6 max-w-md mx-auto">
                Connect your first social media account to start publishing and managing your content from one place.
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
