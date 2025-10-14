'use client';

import { useEffect, useState, useCallback, Suspense } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { SocialAccountsService } from '@/services';
import { SocialPlatform } from '@/types/social-account';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

export const dynamic = 'force-dynamic';

// Module-level Set to track processed OAuth codes (survives React Strict Mode remounts)
const processedCodes = new Set<string>();

function FacebookOAuthCallbackContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [isProcessing, setIsProcessing] = useState(true);
  const [result, setResult] = useState<{ success: boolean; message: string } | null>(null);

  const handleOAuthCallback = useCallback(async () => {
    try {
      // Extract parameters from URL
      const code = searchParams.get('code');
      const state = searchParams.get('state');
      const error = searchParams.get('error');
      const errorDescription = searchParams.get('error_description');

      // Prevent duplicate processing (especially in React Strict Mode)
      // Using module-level Set that survives component remounts
      if (code && processedCodes.has(code)) {
        return;
      }

      if (error) {
        setResult({
          success: false,
          message: errorDescription || `OAuth error: ${error}`
        });
        setIsProcessing(false);
        return;
      }

      if (!code || !state) {
        setResult({
          success: false,
          message: 'Missing required OAuth parameters'
        });
        setIsProcessing(false);
        return;
      }

      // Mark as processed BEFORE making the request
      if (code) {
        processedCodes.add(code);
      }

      // Handle the OAuth callback
      const response = await SocialAccountsService.handleOAuthCallback({
        platform: SocialPlatform.FACEBOOK,
        code,
        state,
        redirect_uri: `${window.location.origin}/social-accounts/callback/facebook`,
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
      console.error('Facebook OAuth callback error:', error);
      setResult({
        success: false,
        message: error.message || 'Failed to process Facebook OAuth callback'
      });
    } finally {
      setIsProcessing(false);
    }
  }, [searchParams, router]);

  useEffect(() => {
    handleOAuthCallback();
  }, [handleOAuthCallback]);

  const handleRetry = () => {
    router.push('/social-accounts');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 p-4">
      <div className="w-full max-w-md">
        <Card className="backdrop-blur-xl bg-white/90 dark:bg-gray-900/90 shadow-2xl border-0">
          <CardHeader className="text-center">
            <div className="mx-auto w-16 h-16 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-2xl mb-4">
              {isProcessing ? (
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
              ) : result?.success ? (
                '✅'
              ) : (
                '❌'
              )}
            </div>
            <CardTitle className="text-xl font-bold text-gray-900 dark:text-white">
              {isProcessing ? 'Connecting Facebook...' :
                result?.success ? 'Facebook Connected!' : 'Connection Failed'}
            </CardTitle>
          </CardHeader>

          <CardContent className="text-center space-y-4">
            {isProcessing ? (
              <p className="text-gray-600 dark:text-gray-400">
                Please wait while we connect your Facebook account...
              </p>
            ) : (
              <>
                <p className="text-gray-600 dark:text-gray-400 whitespace-pre-line">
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
                      className="w-full bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white"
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

export default function FacebookOAuthCallbackPage() {
  return (
    <Suspense>
      <FacebookOAuthCallbackContent />
    </Suspense>
  );
}
