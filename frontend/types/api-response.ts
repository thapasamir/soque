// Backend API Response Format
export interface ApiResponse<T = any> {
  status: 'SUCCESS' | 'FAILURE';
  message: string;
  data: T | null;
}

// Success Response
export interface SuccessResponse<T = any> extends ApiResponse<T> {
  status: 'SUCCESS';
  data: T;
}

// Error Response  
export interface ErrorResponse extends ApiResponse<null> {
  status: 'FAILURE';
  data: null;
}

// Auth specific responses
export interface AuthSuccessResponse extends SuccessResponse {
  data: {
    access_token: string;
    refresh_token: string;
    token_type: string;
    user: {
      id: number;
      email: string;
      username: string;
      first_name: string;
      last_name: string;
      phone_number?: string;
      is_active: boolean;
      is_verified: boolean;
      created_at: string;
      updated_at?: string;
    };
  };
}

export interface UserProfileResponse extends SuccessResponse {
  data: {
    id: number;
    email: string;
    username: string;
    first_name: string;
    last_name: string;
    phone_number?: string;
    is_active: boolean;
    is_verified: boolean;
    created_at: string;
    updated_at?: string;
  };
}
