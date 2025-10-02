// App configuration constants
export const APP_CONFIG = {
  name: 'Soque',
  description: 'Social Media Management Platform',
  version: '1.0.0',
  author: 'Soque Team',
  website: 'https://soque.com',
  supportEmail: 'thapa.qw12@gmail.com',
} as const;

// API configuration
export const API_CONFIG = {
  baseUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:9000/api/v1',
  timeout: 30000,
  retryAttempts: 3,
} as const;

// UI constants
export const UI_CONFIG = {
  defaultPageSize: 20,
  maxFileSize: 5 * 1024 * 1024, // 5MB
  supportedImageTypes: ['image/jpeg', 'image/png', 'image/webp', 'image/gif'],
  toastDuration: {
    success: 4000,
    error: 5000,
    info: 4000,
    warning: 4000,
  },
} as const;

// Social platform constants
export const SOCIAL_PLATFORMS = {
  FACEBOOK: 'facebook',
  INSTAGRAM: 'instagram', 
  LINKEDIN: 'linkedin',
  TWITTER: 'twitter',
} as const;

// Route paths
export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  DASHBOARD: '/dashboard',
  SOCIAL_ACCOUNTS: '/social-accounts',
  CALENDAR: '/calendar',
  SETTINGS: '/settings',
  PRIVACY_POLICY: '/privacy-policy',
} as const;

// Local storage keys
export const STORAGE_KEYS = {
  AUTH_TOKEN: 'soque_auth_token',
  REFRESH_TOKEN: 'soque_refresh_token',
  USER_PREFERENCES: 'soque_user_preferences',
  THEME: 'soque_theme',
} as const;
