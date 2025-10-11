import { useState, useEffect, useCallback } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import { POST_KEYS } from '@/services/posts/posts.hooks';
import { usePostSSE, PostSSEMessage } from './use-post-sse';

export interface PublishStatus {
  isPublishing: boolean;
  status: 'idle' | 'publishing' | 'completed' | 'failed';
  successCount: number;
  errorCount: number;
  errors: string[];
  platformResults: Array<{
    platform: string;
    success: boolean;
    message?: string;
    platform_post_id?: string;
  }>;
}

export function usePublishStatus(postId: number | null) {
  const queryClient = useQueryClient();
  const [status, setStatus] = useState<PublishStatus>({
    isPublishing: false,
    status: 'idle',
    successCount: 0,
    errorCount: 0,
    errors: [],
    platformResults: [],
  });

  const handleSSEMessage = useCallback((message: PostSSEMessage) => {
    if (message.type === 'post_update' && message.status) {
      const newStatus = message.status === 'completed' ? 'completed' : 
                       message.status === 'failed' ? 'failed' : 
                       'publishing';

      setStatus((prev) => ({
        ...prev,
        status: newStatus,
        isPublishing: newStatus === 'publishing',
        successCount: message.success_count || 0,
        errorCount: message.error_count || 0,
        errors: message.errors || [],
        platformResults: message.platform_results || [],
      }));

      // Refetch post data when publishing completes or fails
      if (newStatus === 'completed' || newStatus === 'failed') {
        // Invalidate and refetch all post queries
        queryClient.invalidateQueries({ queryKey: POST_KEYS.all });
        
        if (postId) {
          queryClient.refetchQueries({ queryKey: POST_KEYS.detail(postId) });
        }
        queryClient.refetchQueries({ queryKey: POST_KEYS.lists() });

        // Show toast notifications
        if (newStatus === 'completed' && message.success_count && message.success_count > 0) {
          toast.success(
            `Post published successfully to ${message.success_count} platform${message.success_count > 1 ? 's' : ''}!`,
            { duration: 4000 }
          );
        } else if (newStatus === 'failed') {
          const errorMsg = message.errors?.[0] || 'Post publishing failed';
          toast.error(errorMsg, { duration: 6000 });
        }
      }
    }
  }, [postId, queryClient]);

  const [shouldConnect, setShouldConnect] = useState(false);

  const { isConnected, connect, disconnect } = usePostSSE({
    postId,
    onMessage: handleSSEMessage,
    onError: (error) => {
      console.error('SSE error:', error);
    },
    enabled: !!postId && shouldConnect,
  });

  const startPublishing = useCallback(() => {
    setStatus((prev) => ({
      ...prev,
      isPublishing: true,
      status: 'publishing',
      errors: [],
    }));
    setShouldConnect(true);
  }, []);

  const stopPublishing = useCallback(() => {
    setShouldConnect(false);
    disconnect();
    setStatus((prev) => ({
      ...prev,
      isPublishing: false,
      status: 'idle',
    }));
  }, [disconnect]);

  useEffect(() => {
    // Clean up on unmount or when postId changes
    return () => {
      setShouldConnect(false);
      disconnect();
    };
  }, [postId]); // Only depend on postId, not disconnect (which changes on every render)

  return {
    status,
    isConnected,
    startPublishing,
    stopPublishing,
  };
}

