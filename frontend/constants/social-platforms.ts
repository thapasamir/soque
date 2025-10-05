import { SocialPlatform, PlatformConfig } from '@/types/social-account';

export const PLATFORM_CONFIGS: Record<SocialPlatform, PlatformConfig> = {
  [SocialPlatform.FACEBOOK]: {
    id: SocialPlatform.FACEBOOK,
    name: 'Facebook',
    description: 'Connect your Facebook page to schedule posts, manage comments, and track engagement.',
    icon: 'Facebook',
    color: 'text-blue-600',
    bgColor: 'bg-blue-50 dark:bg-blue-900/20',
    features: [
      'Schedule posts',
      'Auto-reply to comments',
      'Track page insights',
      'Manage multiple pages'
    ]
  },
  [SocialPlatform.INSTAGRAM]: {
    id: SocialPlatform.INSTAGRAM,
    name: 'Instagram',
    description: 'Automate your Instagram posts, stories, and engage with your audience.',
    icon: 'Instagram',
    color: 'text-pink-600',
    bgColor: 'bg-pink-50 dark:bg-pink-900/20',
    features: [
      'Schedule posts & stories',
      'Auto-engage with followers',
      'Content planning',
      'Analytics & insights'
    ]
  },
  [SocialPlatform.TWITTER]: {
    id: SocialPlatform.TWITTER,
    name: 'Twitter / X',
    description: 'Schedule tweets, manage your Twitter presence, and engage with your audience.',
    icon: 'Twitter',
    color: 'text-blue-400',
    bgColor: 'bg-blue-50 dark:bg-blue-900/20',
    features: [
      'Schedule tweets',
      'Post with media (up to 4 images)',
      'Hashtag management',
      'Engagement tracking'
    ]
  }
};

export const AVAILABLE_PLATFORMS = Object.values(PLATFORM_CONFIGS);
