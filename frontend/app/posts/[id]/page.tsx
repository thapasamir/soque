'use client';

import { useParams, useRouter } from 'next/navigation';
import { ArrowLeft, Edit, Trash2, Send, Calendar, Hash, Image as ImageIcon, Video } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useGetPost, useDeletePost, usePublishPost } from '@/services';
import { PostStatus } from '@/types/post';
import { formatDistanceToNow } from 'date-fns';
import { toast } from 'sonner';
import Link from 'next/link';
import { Label } from '@/components/ui/label';
import { getPostStatusColor } from '@/lib/status-utils';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { usePublishStatus } from '@/hooks/use-publish-status';
import { useEffect } from 'react';

export default function PostDetailPage() {
  const params = useParams();
  const router = useRouter();
  const postId = parseInt(params.id as string);

  const { data: post, isLoading, refetch: refetchPost } = useGetPost(postId);
  const deletePost = useDeletePost();
  const publishPost = usePublishPost();
  const { status: publishStatus, startPublishing } = usePublishStatus(postId);

  // Auto-refresh when publishing completes
  useEffect(() => {
    if (publishStatus.status === 'completed' || publishStatus.status === 'failed') {
      const timer = setTimeout(() => {
        refetchPost();
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [publishStatus.status, refetchPost]);

  const handleDelete = async () => {
    if (confirm('Are you sure you want to delete this post?')) {
      try {
        await deletePost.mutateAsync(postId);
        toast.success('Post deleted successfully');
        router.push('/posts');
      } catch (error) {
        toast.error('Failed to delete post');
      }
    }
  };

  const handlePublish = async () => {
    try {
      await publishPost.mutateAsync(postId);
      startPublishing();
      toast.info('Publishing started. You will be notified when it completes.');
    } catch (error) {
      // Error message is already shown by apiRequest via handleApiError
    }
  };

  if (isLoading) {
    return <PageLoadingSkeleton />;
  }

  if (!post) {
    return (
      <div className="p-6">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-4">Post Not Found</h1>
          <Link href="/posts">
            <Button variant="outline">Back to Posts</Button>
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link href="/posts">
            <Button variant="outline" size="sm">
              <ArrowLeft className="w-4 h-4" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold">{post.title}</h1>
            <div className="flex items-center gap-2 mt-1">
              <Badge className={getPostStatusColor(post.status)}>
                {post.status}
              </Badge>
              {post.created_at && (
                <span className="text-gray-500 text-sm">
                  Created {formatDistanceToNow(new Date(post.created_at), { addSuffix: true })}
                </span>
              )}
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {(post.status === PostStatus.DRAFT || post.status === PostStatus.FAILED) && (
            <Button
              onClick={handlePublish}
              disabled={publishPost.isPending || publishStatus.status === 'publishing'}
              className={post.status === PostStatus.FAILED ? "bg-orange-500 hover:bg-orange-600" : "bg-green-500 hover:bg-green-600"}
            >
              <Send className="w-4 h-4 mr-2" />
              {publishStatus.status === 'publishing' ? 'Publishing...' : (post.status === PostStatus.FAILED ? 'Retry Publishing' : 'Publish')}
            </Button>
          )}
          <Link href={`/posts/${postId}/edit`}>
            <Button variant="outline">
              <Edit className="w-4 h-4 mr-2" />
              Edit
            </Button>
          </Link>
          <Button
            variant="outline"
            onClick={handleDelete}
            disabled={deletePost.isPending}
            className="text-red-600 hover:text-red-700"
          >
            <Trash2 className="w-4 h-4 mr-2" />
            Delete
          </Button>
        </div>
      </div>

      {/* Post Content */}
      <Card>
        <CardHeader>
          <CardTitle>Content</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <Label>Main Content</Label>
            <div className="mt-1 p-3 bg-gray-50 rounded-md">
              <p className="whitespace-pre-wrap">{post.content}</p>
            </div>
          </div>

          {post.caption && (
            <div>
              <Label>Social Media Caption</Label>
              <div className="mt-1 p-3 bg-gray-50 rounded-md">
                <p className="whitespace-pre-wrap">{post.caption}</p>
              </div>
            </div>
          )}

          {post.hashtags && post.hashtags.length > 0 && (
            <div>
              <Label>Hashtags</Label>
              <div className="mt-1 flex flex-wrap gap-2">
                {post.hashtags.map((tag, index) => (
                  <Badge key={index} variant="outline" className="text-blue-600">
                    <Hash className="w-3 h-3 mr-1" />
                    {tag.replace('#', '')}
                  </Badge>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Media */}
      {post.media && post.media.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Media Files ({post.media.length})</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              {post.media.map((media, index) => (
                <div key={index} className="border rounded-lg p-3">
                  <div className="flex items-center gap-2 mb-2">
                    {media.media_type === 'image' ? (
                      <ImageIcon className="w-4 h-4 text-blue-500" />
                    ) : (
                      <Video className="w-4 h-4 text-purple-500" />
                    )}
                    <span className="text-sm font-medium">{media.media_type}</span>
                  </div>
                  {media.file_name && (
                    <p className="text-xs text-gray-600 truncate">{media.file_name}</p>
                  )}
                  {media.file_size && (
                    <p className="text-xs text-gray-500">
                      {(media.file_size / 1024 / 1024).toFixed(2)} MB
                    </p>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Platform Posts */}
      {post.platform_posts && post.platform_posts.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Platform Posts ({post.platform_posts.length})</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {post.platform_posts.map((platformPost, index) => (
                <div key={index} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span className="font-medium capitalize">{platformPost.platform}</span>
                      {platformPost.platform_config?.type === 'facebook' && platformPost.platform_config?.page_ids?.[0] && (
                        <span className="text-sm text-gray-600">
                          (Page: {platformPost.platform_config.page_ids[0]})
                        </span>
                      )}
                    </div>
                    <Badge className={getPostStatusColor(platformPost.status)}>
                      {platformPost.status}
                    </Badge>
                  </div>

                  {platformPost.platform_post_id && (
                    <p className="text-sm text-gray-600">
                      Platform ID: {platformPost.platform_post_id}
                    </p>
                  )}

                  {platformPost.error_message && (
                    <p className="text-sm text-red-600 mt-1">
                      Error: {platformPost.error_message}
                    </p>
                  )}

                  {platformPost.published_at && (
                    <p className="text-sm text-gray-500 mt-1">
                      Published: {formatDistanceToNow(new Date(platformPost.published_at), { addSuffix: true })}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Scheduling */}
      {post.scheduled_at && (
        <Card>
          <CardHeader>
            <CardTitle>Scheduling</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Calendar className="w-4 h-4 text-blue-500" />
              <span>Scheduled for: {new Date(post.scheduled_at).toLocaleString()}</span>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
