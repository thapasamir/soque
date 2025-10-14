'use client';

import { useEffect, useState, useCallback, Suspense } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { SocialAccountsService } from '@/services';
import { SocialPlatform } from '@/types/social-account';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

export const dynamic = 'force-dynamic';

function OAuthCallbackContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [isProcessing, setIsProcessing] = useState(true);
  const [result, setResult] = useState<{ success: boolean; message: string } | null>(null);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  const determinePlatform = useCallback((): SocialPlatform | null => {
    // Try to determine from state parameter first
    const state = searchParams.get('state');
    if (state) {
      try {
        const stateData = JSON.parse(atob(state));
        if (stateData.platform) {
          return stateData.platform as SocialPlatform;
        }
      } catch {
        // Fallback to URL-based detection
      }
    }

    // Fallback: determine from referrer or URL patterns
    const referrer = document.referrer;
    const pathname = window.location.pathname;

    // Check URL path first
    if (pathname.includes('/twitter')) {
      return SocialPlatform.TWITTER;
    }
    if (pathname.includes('/instagram')) {
      return SocialPlatform.INSTAGRAM;
    }
    if (pathname.includes('/facebook')) {
      return SocialPlatform.FACEBOOK;
    }

    // Check referrer
    if (referrer.includes('twitter.com') || referrer.includes('x.com')) {
      return SocialPlatform.TWITTER;
    }
    if (referrer.includes('facebook.com')) {
      return SocialPlatform.FACEBOOK;
    }
    if (referrer.includes('instagram.com')) {
      return SocialPlatform.INSTAGRAM;
    }

    // Default to Facebook if we can't determine
    return SocialPlatform.FACEBOOK;
  }, [searchParams]);

  useEffect(() => {
    const handleOAuthCallback = async () => {
      try {
        // Extract parameters from URL
        const code = searchParams.get('code');
        const state = searchParams.get('state');
        const error = searchParams.get('error');
        const errorDescription = searchParams.get('error_description');

        // Determine platform from URL path or state
        const platform = determinePlatform();

        if (!platform) {
          setResult({
            success: false,
            message: 'Unable to determine platform from callback'
          });
          return;
        }

        if (error) {
          setResult({
            success: false,
            message: errorDescription || `OAuth error: ${error}`
          });
          return;
        }

        if (!code || !state) {
          setResult({
            success: false,
            message: 'Missing required OAuth parameters'
          });
          return;
        }

        // Handle the OAuth callback
        const response = await SocialAccountsService.handleOAuthCallback({
          platform,
          code,
          state,
          redirect_uri: `${window.location.origin}/social-accounts/callback`,
          error: error || undefined,
          error_description: errorDescription || undefined
        });

        setResult({
          success: response.success,
          message: response.message
        });

        // Redirect to social accounts page after success
        if (response.success) {
          setTimeout(() => {
            router.push('/social-accounts');
          }, 2000);
        }

      } catch (error: any) {
        console.error('OAuth callback error:', error);
        setResult({
          success: false,
          message: error.message || 'Failed to process OAuth callback'
        });
      } finally {
        setIsProcessing(false);
      }
    };

    handleOAuthCallback();
  }, [searchParams, router, determinePlatform]);


  const handleRetry = () => {
    router.push('/social-accounts');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-orange-50 via-amber-50 to-yellow-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 p-4">
      <div className="w-full max-w-md">
        <Card className="backdrop-blur-xl bg-white/90 dark:bg-gray-900/90 shadow-2xl border-0">
          <CardHeader className="text-center">
            <div className="mx-auto w-16 h-16 bg-gradient-to-br from-orange-500 to-red-500 rounded-full flex items-center justify-center text-2xl mb-4">
              {isProcessing ? (
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
              ) : result?.success ? (
                '✅'
              ) : (
                '❌'
              )}
            </div>
            <CardTitle className="text-xl font-bold text-gray-900 dark:text-white">
              {isProcessing ? 'Processing Connection...' :
                result?.success ? 'Connection Successful!' : 'Connection Failed'}
            </CardTitle>
          </CardHeader>

          <CardContent className="text-center space-y-4">
            {isProcessing ? (
              <p className="text-gray-600 dark:text-gray-400">
                Please wait while we connect your social media account...
              </p>
            ) : (
              <>
                <p className="text-gray-600 dark:text-gray-400">
                  {result?.message}
                </p>

                {result?.success ? (
                  <div className="space-y-2">
                    <p className="text-sm text-green-600 dark:text-green-400">
                      Redirecting you back to social accounts...
                    </p>
                    <div className="animate-pulse flex justify-center">
                      <div className="h-2 w-32 bg-green-200 dark:bg-green-800 rounded"></div>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <Button
                      onClick={handleRetry}
                      className="w-full bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white"
                    >
                      Back to Social Accounts
                    </Button>
                  </div>
                )}
              </>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default function OAuthCallbackPage() {
  return (
    <Suspense>
      <OAuthCallbackContent />
    </Suspense>
  );
}
