import { Badge } from '@/components/ui/badge';
import { PostStatus } from '@/types/post';
import { SocialAccountStatus } from '@/types/social-account';

/**
 * Get status color for post statuses
 */
export function getPostStatusColor(status: string): string {
  switch (status) {
    case PostStatus.PUBLISHED:
      return 'bg-green-100 text-green-800';
    case PostStatus.SCHEDULED:
      return 'bg-blue-100 text-blue-800';
    case PostStatus.DRAFT:
      return 'bg-gray-100 text-gray-800';
    case PostStatus.FAILED:
      return 'bg-red-100 text-red-800';
    default:
      return 'bg-gray-100 text-gray-800';
  }
}

/**
 * Get status badge for social account statuses
 */
export function getSocialAccountStatusBadge(status: SocialAccountStatus, isActive: boolean) {
  if (!isActive) {
    return <Badge variant="secondary">Inactive</Badge>;
  }
  
  switch (status) {
    case SocialAccountStatus.ACTIVE:
      return <Badge variant="default" className="bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200">Active</Badge>;
    case SocialAccountStatus.EXPIRED:
      return <Badge variant="destructive">Expired</Badge>;
    case SocialAccountStatus.ERROR:
      return <Badge variant="destructive">Error</Badge>;
    default:
      return <Badge variant="secondary">Unknown</Badge>;
  }
}

