import { useEffect, useRef, useState, useCallback } from 'react';
import { API_CONFIG } from '@/lib/constants';
import { useAuth } from '@/providers/auth-provider';

export interface PostSSEMessage {
  type: 'connected' | 'post_update' | 'error';
  post_id?: number;
  status?: 'completed' | 'failed' | 'publishing';
  platform_results?: Array<{
    platform: string;
    success: boolean;
    message?: string;
    platform_post_id?: string;
  }>;
  success_count?: number;
  error_count?: number;
  errors?: string[];
  message?: string;
  timestamp?: number;
}

export interface UsePostSSEReturn {
  isConnected: boolean;
  isConnecting: boolean;
  connect: () => void;
  disconnect: () => void;
}

export interface UsePostSSEOptions {
  postId: number | null;
  onMessage?: (message: PostSSEMessage) => void;
  onError?: (error: Event) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
  enabled?: boolean;
}

export function usePostSSE(options: UsePostSSEOptions) {
  const { postId, onMessage, onError, onConnect, onDisconnect, enabled = true } = options;
  const { token } = useAuth();
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const eventSourceRef = useRef<EventSource | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;

  const connect = useCallback(() => {
    if (!enabled || !postId || !token || isConnecting || isConnected) {
      return;
    }

    // Close existing connection if any
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }

    setIsConnecting(true);

    try {
      // Remove trailing slash from baseUrl if present
      let baseUrl = API_CONFIG.baseUrl.replace(/\/$/, '');
      
      // If baseUrl doesn't already end with /api/v1, add it
      if (!baseUrl.endsWith('/api/v1')) {
        baseUrl = baseUrl.endsWith('/api') 
          ? `${baseUrl}/v1` 
          : `${baseUrl}/api/v1`;
      }
      
      const url = `${baseUrl}/posts/${postId}/status?token=${token}`;
      const eventSource = new EventSource(url);
      
      // Set connection timeout
      const connectionTimeout = setTimeout(() => {
        if (eventSource.readyState === EventSource.CONNECTING) {
          eventSource.close();
          setIsConnecting(false);
          onError?.(new Event('timeout'));
        }
      }, 10000); // 10 second timeout
      
      eventSource.onopen = () => {
        clearTimeout(connectionTimeout);
        setIsConnected(true);
        setIsConnecting(false);
        reconnectAttemptsRef.current = 0;
        onConnect?.();
      };

      eventSource.onmessage = (event) => {
        try {
          const data: PostSSEMessage = JSON.parse(event.data);
          
          // Validate message structure
          if (!data || typeof data !== 'object') {
            console.warn('Invalid SSE message format:', event.data);
            return;
          }
          
          onMessage?.(data);
        } catch (error) {
          console.error('Error parsing SSE message:', error, event.data);
          onError?.(error as Event);
        }
      };

      eventSource.onerror = (error) => {
        setIsConnecting(false);
        setIsConnected(false);
        
        if (eventSource.readyState === EventSource.CLOSED) {
          onDisconnect?.();
          
          // Only attempt to reconnect if enabled and haven't exceeded max attempts
          // Don't reconnect if connection was refused (server down)
          if (enabled && reconnectAttemptsRef.current < maxReconnectAttempts) {
            reconnectAttemptsRef.current++;
            const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 10000);
            
            reconnectTimeoutRef.current = setTimeout(() => {
              // Only reconnect if still enabled
              if (enabled) {
                connect();
              }
            }, delay);
          } else {
            // Max reconnection attempts reached or connection refused
            onError?.(error);
          }
        } else {
          // Connection error but not closed - might be temporary
          onError?.(error);
        }
      };

      eventSourceRef.current = eventSource;
    } catch (error) {
      setIsConnecting(false);
      onError?.(error as Event);
    }
  }, [postId, token, enabled, isConnecting, isConnected, onMessage, onError, onConnect, onDisconnect]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
      setIsConnected(false);
      setIsConnecting(false);
      onDisconnect?.();
    }
  }, [onDisconnect]);

  useEffect(() => {
    if (enabled && postId && token && !isConnected && !isConnecting) {
      connect();
    }

    return () => {
      // Only disconnect if we're actually disconnecting (not just re-rendering)
      if (!enabled || !postId) {
        disconnect();
      }
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [enabled, postId, token]); // Only depend on these core values, not callbacks

  return {
    isConnected,
    isConnecting,
    connect,
    disconnect,
  } as UsePostSSEReturn;
}

