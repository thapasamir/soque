'use client';

import { useEffect, useState } from 'react';
import { Plus, Search, Filter, MoreHorizontal } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useGetPosts, useDeletePost, usePublishPost } from '@/services';
import { PostStatus } from '@/types/post';
import { formatDistanceToNow } from 'date-fns';
import Link from 'next/link';
import { toast } from 'sonner';
import { getPostStatusColor } from '@/lib/status-utils';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { usePublishStatus } from '@/hooks/use-publish-status';

export default function PostsPage() {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [publishingPostId, setPublishingPostId] = useState<number | null>(null);

  const { data: postsData, isLoading, error, refetch: refetchPosts } = useGetPosts({
    search: searchTerm || undefined,
    status: statusFilter || undefined,
  });

  const deletePost = useDeletePost();
  const publishPost = usePublishPost();
  const { status: publishStatus, startPublishing } = usePublishStatus(publishingPostId);

  // Auto-refresh when publishing completes
  useEffect(() => {
    if (publishStatus.status === 'completed' || publishStatus.status === 'failed') {
      const timer = setTimeout(() => {
        refetchPosts();
        setPublishingPostId(null);
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [publishStatus.status, refetchPosts]);

  const handleDelete = async (postId: number) => {
    if (confirm('Are you sure you want to delete this post?')) {
      try {
        await deletePost.mutateAsync(postId);
        toast.success('Post deleted successfully');
        // The hook will automatically refetch the list
      } catch (error) {
        toast.error('Failed to delete post');
      }
    }
  };

  const handlePublish = async (postId: number) => {
    try {
      await publishPost.mutateAsync(postId);
      setPublishingPostId(postId);
      startPublishing();
      toast.info('Publishing started. You will be notified when it completes.');
    } catch (error) {
      // Error message is already shown by apiRequest via handleApiError
    }
  };

  if (isLoading) {
    return <PageLoadingSkeleton />;
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">Posts</h1>
          <p className="text-gray-600 mt-1">Manage your social media posts</p>
        </div>
        <Link href="/posts/create">
          <Button className="bg-orange-500 hover:bg-orange-600">
            <Plus className="w-4 h-4 mr-2" />
            Create Post
          </Button>
        </Link>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-4">
          <div className="flex gap-4 items-center">
            <div className="relative flex-1">
              <Search className="w-4 h-4 absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
              <Input
                placeholder="Search posts..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10"
              />
            </div>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-3 py-2 border rounded-md"
            >
              <option value="">All Status</option>
              <option value="draft">Draft</option>
              <option value="scheduled">Scheduled</option>
              <option value="published">Published</option>
              <option value="failed">Failed</option>
            </select>
          </div>
        </CardContent>
      </Card>

      {/* Posts List */}
      {postsData?.posts?.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <div className="text-gray-400 mb-4">
              <Plus className="w-12 h-12 mx-auto" />
            </div>
            <h3 className="text-lg font-semibold mb-2">No posts yet</h3>
            <p className="text-gray-600 mb-4">Create your first social media post to get started</p>
            <Link href="/posts/create">
              <Button className="bg-orange-500 hover:bg-orange-600">
                Create Your First Post
              </Button>
            </Link>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {postsData?.posts?.map((post) => (
            <Card key={post.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-6">
                <div className="flex justify-between items-start mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <Link href={`/posts/${post.id}`}>
                        <h3 className="text-lg font-semibold hover:text-orange-600 cursor-pointer">
                          {post.title}
                        </h3>
                      </Link>
                      <Badge className={getPostStatusColor(post.status)}>
                        {post.status}
                      </Badge>
                    </div>
                    <p className="text-gray-600 line-clamp-2">{post.content}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    {(post.status === PostStatus.DRAFT || post.status === PostStatus.FAILED) && (
                      <Button
                        size="sm"
                        onClick={() => handlePublish(Number(post.id))}
                        disabled={publishPost.isPending || (publishingPostId === post.id && publishStatus.status === 'publishing')}
                        className={post.status === PostStatus.FAILED ? "bg-orange-500 hover:bg-orange-600" : "bg-green-500 hover:bg-green-600"}
                      >
                        {post.status === PostStatus.FAILED ? 'Retry' : 'Publish'}
                        {publishingPostId === post.id && publishStatus.status === 'publishing' && '...'}
                      </Button>
                    )}
                    <Link href={`/posts/${post.id}`}>
                      <Button size="sm" variant="outline">
                        View
                      </Button>
                    </Link>
                    <Link href={`/posts/${post.id}/edit`}>
                      <Button size="sm" variant="outline">
                        Edit
                      </Button>
                    </Link>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleDelete(Number(post.id))}
                      disabled={deletePost.isPending}
                      className="text-red-600 hover:text-red-700"
                    >
                      Delete
                    </Button>
                  </div>
                </div>

                <div className="flex justify-between items-center text-sm text-gray-500">
                  <div className="flex items-center gap-4">
                    <span>Platforms: {post.platform_posts?.length || 0}</span>
                    <span>Media: {post.media?.length || 0}</span>
                    {post.hashtags?.length > 0 && (
                      <span>Hashtags: {post.hashtags.length}</span>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    {post.scheduled_at && (
                      <span>Scheduled: {formatDistanceToNow(new Date(post.scheduled_at), { addSuffix: true })}</span>
                    )}
                    {post.created_at && (
                      <span>Created {formatDistanceToNow(new Date(post.created_at), { addSuffix: true })}</span>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Pagination */}
      {postsData && postsData.total_pages > 1 && (
        <div className="flex justify-center gap-2">
          {[...Array(postsData.total_pages)].map((_, i) => (
            <Button
              key={i}
              size="sm"
              variant={postsData.page === i + 1 ? "default" : "outline"}
            >
              {i + 1}
            </Button>
          ))}
        </div>
      )}
    </div>
  );
}
