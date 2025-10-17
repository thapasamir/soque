import { BaseEntity } from './common'

export interface User extends BaseEntity {
  email: string
  name: string
  avatar?: string
  role: UserRole
  isActive: boolean
  lastLoginAt?: string
  preferences: UserPreferences
}

export enum UserRole {
  ADMIN = 'admin',
  USER = 'user',
  VIEWER = 'viewer'
}

export interface UserPreferences {
  language: string
  timezone: string
  dateFormat: string
  notifications: NotificationPreferences
  theme: 'light' | 'dark' | 'system'
}

export interface NotificationPreferences {
  email: boolean
  push: boolean
  inApp: boolean
  postPublished: boolean
  schedulingReminders: boolean
  accountIssues: boolean
  weeklyReports: boolean
}

export interface CreateUserRequest {
  email: string
  name: string
  password: string
  role?: UserRole
}

export interface UpdateUserRequest {
  name?: string
  avatar?: string
  preferences?: Partial<UserPreferences>
}

export interface LoginRequest {
  email: string
  password: string
}

export interface LoginResponse {
  user: User
  token: string
  refreshToken: string
}

import { User as AuthUser } from './auth';

/**
 * User search parameters
 */
export interface UserSearchParams {
  query: string;
  limit?: number;
}

/**
 * User search result from API
 */
export interface UserSearchResult {
  users: AuthUser[];
  total: number;
}
