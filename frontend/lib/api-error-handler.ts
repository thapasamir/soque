import { toast } from 'sonner';
import { AxiosError } from 'axios';

interface BackendErrorResponse {
  status: 'FAILURE';
  message: string;
  data?: {
    error_type?: string;
    error_message?: string;
    support_message?: string;
    errors?: Record<string, string[]>;
  };
}

interface BackendSuccessResponse<T> {
  status: 'SUCCESS';
  message: string;
  data: T;
}

/**
 * User-friendly error messages for different HTTP status codes
 */
const STATUS_MESSAGES: Record<number, string> = {
  400: 'Invalid request. Please check your input and try again.',
  401: 'Your session has expired. Please log in again.',
  403: 'You do not have permission to perform this action.',
  404: 'The requested resource was not found.',
  409: 'This action conflicts with existing data.',
  422: 'Please check your input and try again.',
  429: 'Too many requests. Please wait a moment and try again.',
  500: 'Oops! Something went wrong. Please try again later. If this persists, contact our support team.',
  502: 'Server is temporarily unavailable. Please try again later.',
  503: 'Service is temporarily unavailable. Please try again later.',
};

/**
 * Centralized error handler for API calls
 * Handles toast notifications and error transformation
 */
export function handleApiError(error: unknown, customMessage?: string): never {
  if (error instanceof AxiosError) {
    const statusCode = error.response?.status;
    const backendError = error.response?.data as BackendErrorResponse;
    
    // Use backend message if available, otherwise use status-based message
    let errorMessage: string;
    
    if (backendError?.status === 'FAILURE' && backendError.message) {
      errorMessage = customMessage || backendError.message;
    } else if (statusCode && STATUS_MESSAGES[statusCode]) {
      errorMessage = customMessage || STATUS_MESSAGES[statusCode];
    } else if (error.code === 'ECONNABORTED') {
      errorMessage = 'Request timed out. Please check your connection and try again.';
    } else if (error.code === 'ERR_NETWORK') {
      errorMessage = 'Unable to connect to server. Please check your internet connection.';
    } else {
      errorMessage = customMessage || 'An unexpected error occurred. Please try again.';
    }
    
    toast.error(errorMessage);
    throw new Error(errorMessage);
  }
  
  const fallbackMessage = customMessage || 'An unexpected error occurred. Please try again.';
  toast.error(fallbackMessage);
  throw new Error(fallbackMessage);
}

/**
 * Handles successful API responses with optional toast
 */
export function handleApiSuccess<T>(
  response: BackendSuccessResponse<T>,
  showToast: boolean = false
): T {
  if (showToast && response.message) {
    toast.success(response.message);
  }
  return response.data;
}

/**
 * Generic API wrapper that handles errors and success responses
 */
export async function apiRequest<T>(
  request: () => Promise<{ data: BackendSuccessResponse<T> }>,
  options?: {
    successMessage?: string;
    errorMessage?: string;
    showSuccessToast?: boolean;
  }
): Promise<T> {
  try {
    const response = await request();
    
    if (response.data.status === 'SUCCESS') {
      const showToast = options?.showSuccessToast ?? false;
      if (showToast && (options?.successMessage || response.data.message)) {
        toast.success(options?.successMessage || response.data.message);
      }
      return response.data.data;
    } else {
      // Shouldn't reach here but handle just in case
      const errorMessage = options?.errorMessage || 'Request failed';
      toast.error(errorMessage);
      throw new Error(errorMessage);
    }
  } catch (error) {
    return handleApiError(error, options?.errorMessage);
  }
}
