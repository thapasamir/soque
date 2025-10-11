'use client';

import { useState, useEffect } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { ArrowLeft, Save, Eye, Upload, X, Facebook, Instagram, CheckCircle2, Hash, Calendar, CheckCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { useGetPost, useUpdatePost, useUploadMultipleMedia, useGetUserSocialAccounts, useGetUserFacebookPages, useSyncFacebookPages } from '@/services';
import { UpdatePostRequest, MediaFile, PlatformTarget, FacebookPlatformConfig } from '@/types/post';
import { toast } from 'sonner';
import Link from 'next/link';
import { getPostStatusColor } from '@/lib/status-utils';
import { PageLoadingSkeleton } from '@/components/common/loading-skeleton';
import { API_CONFIG } from '@/lib/constants';

// Helper function to get full media URL for display
function getFullMediaUrl(fileUrl: string): string {
  if (!fileUrl) return '';
  if (fileUrl.startsWith('http://') || fileUrl.startsWith('https://')) {
    return fileUrl;
  }
  const baseUrl = API_CONFIG.baseUrl;
  return `${baseUrl}${fileUrl}`;
}

// Helper function to convert full URL back to relative path for saving
function getRelativeMediaUrl(fileUrl: string): string {
  if (!fileUrl) return '';
  if (fileUrl.startsWith('http://') || fileUrl.startsWith('https://')) {
    // Extract relative path from full URL
    const url = new URL(fileUrl);
    return url.pathname;
  }
  return fileUrl; // Already relative
}

export default function EditPostPage() {
  const router = useRouter();
  const params = useParams();
  const postId = parseInt(params.id as string);

  const { data: post, isLoading } = useGetPost(postId);
  const updatePost = useUpdatePost();
  const uploadMedia = useUploadMultipleMedia();
  const { data: socialAccounts } = useGetUserSocialAccounts();
  const { data: facebookPages, isLoading: pagesLoading, error: pagesError, refetch: refetchPages } = useGetUserFacebookPages();
  const syncPages = useSyncFacebookPages();

  const [formData, setFormData] = useState({
    title: '',
    content: '',
    caption: '',
    hashtags: '',
  });

  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [uploadedMedia, setUploadedMedia] = useState<MediaFile[]>([]);
  const [selectedPlatforms, setSelectedPlatforms] = useState<PlatformTarget[]>([]);

  useEffect(() => {
    if (post) {
      setFormData({
        title: post.title,
        content: post.content,
        caption: post.caption || '',
        hashtags: post.hashtags?.join(', ') || '',
      });

      // Initialize platforms from post
      if (post.platform_posts && post.platform_posts.length > 0) {
        const platforms: PlatformTarget[] = [];
        const platformMap = new Map<number, { platform: string; pageIds: string[] }>();

        post.platform_posts.forEach((pp: any) => {
          // Normalize platform name to lowercase
          const platformName = pp.platform?.toLowerCase() || pp.platform;
          if (!platformMap.has(pp.social_account_id)) {
            platformMap.set(pp.social_account_id, { platform: platformName, pageIds: [] });
          }
          // Get page_id from platform_config for Facebook posts
          if (pp.platform_config?.type === 'facebook' && pp.platform_config?.page_ids?.length > 0) {
            platformMap.get(pp.social_account_id)!.pageIds.push(pp.platform_config.page_ids[0]);
          }
        });

        // Create platforms with platform_config
        platformMap.forEach((value, accountId) => {
          let platformConfig;
          if (value.platform === 'facebook') {
            platformConfig = { type: 'facebook' as const, account_id: accountId, page_ids: value.pageIds };
          } else if (value.platform === 'twitter') {
            platformConfig = { type: 'twitter' as const, account_id: accountId };
          } else {
            platformConfig = { type: 'instagram' as const, account_id: accountId };
          }
          
          platforms.push({
            platform: value.platform,
            platform_config: platformConfig
          });
        });

        setSelectedPlatforms(platforms);
      } else {
        setSelectedPlatforms([]);
      }

      // Initialize media from post
      if (post.media && post.media.length > 0) {
        setUploadedMedia(post.media.map((m: any) => ({
          file_id: m.id?.toString() || m.file_id || '',
          file_url: getFullMediaUrl(m.file_url),
          media_type: m.media_type,
          file_name: m.file_name || '',
          file_size: m.file_size,
          mime_type: m.mime_type,
        })));
      } else {
        setUploadedMedia([]);
      }
    }
  }, [post]);

  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    setSelectedFiles(prev => [...prev, ...files]);
  };

  const removeFile = (index: number) => {
    setSelectedFiles(prev => prev.filter((_, i) => i !== index));
  };

  const uploadFiles = async () => {
    if (selectedFiles.length === 0) return;

    try {
      const uploadResults = await uploadMedia.mutateAsync(selectedFiles);
      const mediaFiles: MediaFile[] = uploadResults.map((result: any) => ({
        file_id: result.file_id,
        file_url: result.file_url,
        media_type: result.media_type.startsWith('image') ? 'image' : 'video',
        file_name: result.file_name,
        file_size: result.file_size,
        mime_type: result.mime_type,
      }));
      
      setUploadedMedia(prev => [...prev, ...mediaFiles]);
      setSelectedFiles([]);
      toast.success(`${uploadResults.length} files uploaded successfully`);
    } catch (error) {
      toast.error('Failed to upload files');
    }
  };

  const removeUploadedMedia = (index: number) => {
    setUploadedMedia(prev => prev.filter((_, i) => i !== index));
  };

  const togglePlatform = (accountId: number, platform: string) => {
    setSelectedPlatforms(prev => {
      const existing = prev.find(p => p.platform_config.account_id === accountId);
      if (existing) {
        return prev.filter(p => p.platform_config.account_id !== accountId);
      } else {
        // Create platform with appropriate config
        let platformConfig;
        if (platform === 'facebook') {
          platformConfig = { type: 'facebook' as const, account_id: accountId, page_ids: [] };
        } else if (platform === 'twitter') {
          platformConfig = { type: 'twitter' as const, account_id: accountId };
        } else {
          platformConfig = { type: 'instagram' as const, account_id: accountId };
        }
        return [...prev, { 
          platform, 
          platform_config: platformConfig
        }];
      }
    });
  };

  const updateFacebookPages = (accountId: number, pageIds: string[]) => {
    setSelectedPlatforms(prev => 
      prev.map(p => 
        p.platform_config.account_id === accountId 
          ? { 
              ...p, 
              platform_config: { 
                type: 'facebook' as const,
                account_id: accountId,
                page_ids: pageIds 
              } 
            }
          : p
      )
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // Upload new files first if any (like create page does)
    let allMediaFiles = [...uploadedMedia];
    
    if (selectedFiles.length > 0) {
      try {
        const uploadResults = await uploadMedia.mutateAsync(selectedFiles);
        const newMediaFiles: MediaFile[] = uploadResults.map((result: any) => ({
          file_id: result.file_id,
          file_url: result.file_url,
          media_type: result.media_type.startsWith('image') ? 'image' : 'video',
          file_name: result.file_name,
          file_size: result.file_size,
          mime_type: result.mime_type,
        }));
        
        allMediaFiles = [...allMediaFiles, ...newMediaFiles];
        setSelectedFiles([]);
      } catch (error) {
        toast.error('Failed to upload files');
        return; // Don't proceed if upload fails
      }
    }

    const hashtags = formData.hashtags
      .split(',')
      .map(tag => tag.trim())
      .filter(tag => tag.length > 0)
      .map(tag => tag.startsWith('#') ? tag : `#${tag}`);

    const updateData: UpdatePostRequest = {
      title: formData.title,
      content: formData.content,
      caption: formData.caption || undefined,
      hashtags,
      platforms: selectedPlatforms.length > 0 ? selectedPlatforms : undefined,
      media_files: allMediaFiles.length > 0 
        ? allMediaFiles.map(media => ({
            ...media,
            file_url: media.file_id ? media.file_url : getRelativeMediaUrl(media.file_url), // New uploads already relative, existing media needs conversion
          }))
        : undefined,
    };

    // Validate platforms if provided
    if (updateData.platforms && updateData.platforms.length > 0) {
      // Validate Facebook pages
      for (const platform of updateData.platforms) {
        if (platform.platform === 'facebook') {
          const config = platform.platform_config as FacebookPlatformConfig;
          if (!config.page_ids || config.page_ids.length === 0) {
            toast.error('Please select at least one Facebook page');
            return;
          }
        }
      }
    }

    try {
      await updatePost.mutateAsync({ postId, data: updateData });
      toast.success('Post updated successfully!');
      router.push('/posts');
    } catch (error) {
      toast.error('Failed to update post');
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

  const facebookAccounts = socialAccounts?.filter((acc: any) => 
    acc.platform?.toUpperCase() === 'FACEBOOK' || acc.platform?.toLowerCase() === 'facebook'
  ) || [];
  const instagramAccounts = socialAccounts?.filter((acc: any) => 
    acc.platform?.toUpperCase() === 'INSTAGRAM' || acc.platform?.toLowerCase() === 'instagram'
  ) || [];
  const twitterAccounts = socialAccounts?.filter((acc: any) => 
    acc.platform?.toUpperCase() === 'TWITTER' || acc.platform?.toLowerCase() === 'twitter'
  ) || [];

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
            <h1 className="text-3xl font-bold">Edit Post</h1>
            <p className="text-gray-600 mt-1">Update your social media post</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Badge className={getPostStatusColor(post.status)}>
            {post.status}
          </Badge>
          <Link href={`/posts/${postId}`}>
            <Button variant="outline" size="sm">
              <Eye className="w-4 h-4 mr-2" />
              View
            </Button>
          </Link>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Post Details */}
        <Card>
          <CardHeader>
            <CardTitle>Post Details</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="title">Title *</Label>
              <Input
                id="title"
                value={formData.title}
                onChange={(e) => handleInputChange('title', e.target.value)}
                placeholder="Enter post title..."
                required
              />
            </div>

            <div>
              <Label htmlFor="content">Content *</Label>
              <Textarea
                id="content"
                value={formData.content}
                onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => handleInputChange('content', e.target.value)}
                placeholder="Write your post content..."
                rows={4}
                required
              />
            </div>

            <div>
              <Label htmlFor="caption">Social Media Caption</Label>
              <Textarea
                id="caption"
                value={formData.caption}
                onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => handleInputChange('caption', e.target.value)}
                placeholder="Optional caption for social media..."
                rows={3}
              />
            </div>

            <div>
              <Label htmlFor="hashtags">
                <Hash className="w-4 h-4 inline mr-1" />
                Hashtags
              </Label>
              <Input
                id="hashtags"
                value={formData.hashtags}
                onChange={(e) => handleInputChange('hashtags', e.target.value)}
                placeholder="tag1, tag2, tag3..."
              />
              <p className="text-sm text-gray-500 mt-1">Separate hashtags with commas</p>
            </div>
          </CardContent>
        </Card>

        {/* Platform Selection */}
        <Card>
          <CardHeader>
            <CardTitle>Select Platforms</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Facebook */}
            {facebookAccounts && facebookAccounts.length > 0 && (
              <div>
                <div className="flex justify-between items-center mb-2">
                  <Label className="text-base font-semibold">Facebook</Label>
                  {facebookAccounts.length > 0 && (
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={async () => {
                        try {
                          const result = await syncPages.mutateAsync(facebookAccounts[0].id);
                          await refetchPages();
                          toast.success(`Facebook pages synced successfully! Found ${result.total_synced} pages.`);
                        } catch (error) {
                          toast.error('Failed to sync Facebook pages');
                        }
                      }}
                      disabled={syncPages.isPending}
                    >
                      {syncPages.isPending ? 'Syncing...' : 'Sync Pages'}
                    </Button>
                  )}
                </div>
                {facebookAccounts.map((account: any) => {
                  const isSelected = selectedPlatforms.some(p => p.platform_config.account_id === account.id);
                  const selectedPlatform = selectedPlatforms.find(p => p.platform_config.account_id === account.id);
                  const facebookConfig = selectedPlatform?.platform_config.type === 'facebook'
                    ? selectedPlatform.platform_config as FacebookPlatformConfig
                    : undefined;
                  const accountPages = facebookPages?.pages?.filter(page => 
                    Number(page.social_account_id) === Number(account.id)
                  ) || [];
                  
                  // Check if this account/platform has published posts
                  const publishedPlatformPosts = post?.platform_posts?.filter((pp: any) => 
                    pp.social_account_id === account.id && 
                    pp.platform?.toLowerCase() === 'facebook' &&
                    pp.status === 'PUBLISHED'
                  ) || [];

                  return (
                    <div key={account.id} className="border rounded-lg p-4 mt-2 hover:bg-gray-50">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-3">
                          <input
                            type="checkbox"
                            checked={isSelected}
                            onChange={() => togglePlatform(account.id, 'facebook')}
                            className="w-4 h-4"
                          />
                          <div className="flex items-center gap-3">
                            {account.account_metadata?.profile_info?.profile_picture_url && (
                              <img 
                                src={account.account_metadata.profile_info.profile_picture_url} 
                                alt={account.display_name || account.username}
                                className="w-8 h-8 rounded-full object-cover"
                              />
                            )}
                            <div>
                              <div className="flex items-center gap-2">
                                <span className="font-medium">{account.display_name || account.username}</span>
                                {account.account_metadata?.profile_info?.verified && (
                                  <span className="text-blue-500 text-sm">✓</span>
                                )}
                              </div>
                              {account.account_metadata?.statistics?.follower_count && (
                                <p className="text-xs text-gray-500">
                                  {account.account_metadata.statistics.follower_count.toLocaleString()} followers
                                </p>
                              )}
                            </div>
                          </div>
                        </div>
                        {publishedPlatformPosts.length > 0 && (
                          <div className="flex items-center gap-1 text-xs text-green-600">
                            <CheckCircle className="w-4 h-4" />
                            <span>Published</span>
                          </div>
                        )}
                      </div>

                      {isSelected && (
                        <div className="mt-2 pl-6">
                          <Label className="text-sm">Select Facebook Pages:</Label>
                          {pagesLoading ? (
                            <div className="text-sm text-gray-500 mt-1">Loading pages...</div>
                          ) : accountPages.length > 0 ? (
                            <div className="space-y-2 mt-2">
                              {accountPages.map((page: any) => {
                                // Check if this page has been published
                                const pagePublished = post?.platform_posts?.some((pp: any) => 
                                  pp.platform_config?.page_ids?.includes(page.page_id) &&
                                  pp.status === 'PUBLISHED'
                                );
                                
                                return (
                                  <div key={page.page_id} className="border rounded-lg p-3 hover:bg-gray-50">
                                    <label className="flex items-start gap-3 cursor-pointer">
                                      <input
                                        type="checkbox"
                                        checked={facebookConfig?.page_ids?.includes(page.page_id) || false}
                                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => {
                                          const currentPages = facebookConfig?.page_ids || [];
                                          const newPages = e.target.checked
                                            ? [...currentPages, page.page_id]
                                            : currentPages.filter(id => id !== page.page_id);
                                          updateFacebookPages(account.id, newPages);
                                        }}
                                        className="mt-1"
                                      />
                                      <div className="flex items-start gap-3 flex-1">
                                        {page.picture_url && (
                                          <img 
                                            src={page.picture_url} 
                                            alt={page.name}
                                            className="w-10 h-10 rounded-full object-cover"
                                          />
                                        )}
                                        <div className="flex-1">
                                          <div className="flex items-center gap-2">
                                            <span className="font-medium">{page.name}</span>
                                            {page.is_verified && (
                                              <span className="text-blue-500 text-sm">✓ Verified</span>
                                            )}
                                            {pagePublished && (
                                              <span className="text-green-600 text-xs flex items-center gap-1">
                                                <CheckCircle className="w-3 h-3" />
                                                Published
                                              </span>
                                            )}
                                          </div>
                                          {page.category && (
                                            <p className="text-sm text-gray-600">{page.category}</p>
                                          )}
                                        </div>
                                      </div>
                                    </label>
                                  </div>
                                );
                              })}
                            </div>
                          ) : (
                            <p className="text-xs text-gray-500 mt-1">No pages available. Please sync your Facebook pages.</p>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}

            {/* Instagram */}
            {instagramAccounts && instagramAccounts.length > 0 && (
              <div className="mt-4">
                <h3 className="font-medium mb-2 flex items-center gap-2">
                  <Instagram className="w-5 h-5 text-pink-600" />
                  Instagram
                </h3>
                {instagramAccounts.map((account: any) => {
                  const isSelected = selectedPlatforms.some(
                    p => p.platform_config.account_id === account.id
                  );
                  const publishedPlatformPosts = post?.platform_posts?.filter((pp: any) => 
                    pp.social_account_id === account.id && 
                    pp.platform?.toLowerCase() === 'instagram' &&
                    pp.status === 'PUBLISHED'
                  ) || [];

                  return (
                    <div key={account.id} className="border rounded-lg p-4 mt-2 hover:bg-gray-50">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <input
                            type="checkbox"
                            checked={isSelected}
                            onChange={() => togglePlatform(account.id, 'instagram')}
                            className="w-4 h-4"
                          />
                          <div className="flex items-center gap-3">
                            {account.account_metadata?.profile_info?.profile_picture_url && (
                              <img 
                                src={account.account_metadata.profile_info.profile_picture_url} 
                                alt={account.display_name || account.username}
                                className="w-8 h-8 rounded-full object-cover"
                              />
                            )}
                            <div>
                              <div className="flex items-center gap-2">
                                <span className="font-medium">{account.display_name || account.username}</span>
                                {account.account_metadata?.profile_info?.verified && (
                                  <span className="text-blue-500 text-sm">✓</span>
                                )}
                              </div>
                              {account.account_metadata?.statistics?.follower_count && (
                                <p className="text-xs text-gray-500">
                                  {account.account_metadata.statistics.follower_count.toLocaleString()} followers
                                </p>
                              )}
                              <p className="text-xs text-gray-500">Instagram Business Account</p>
                            </div>
                          </div>
                        </div>
                        {publishedPlatformPosts.length > 0 && (
                          <div className="flex items-center gap-1 text-xs text-green-600">
                            <CheckCircle className="w-4 h-4" />
                            <span>Published</span>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}

            {/* Twitter Accounts */}
            {twitterAccounts && twitterAccounts.length > 0 && (
              <div className="mt-4">
                <h3 className="font-medium mb-2 flex items-center gap-2">
                  <span className="text-blue-400">Twitter / X</span>
                </h3>
                {twitterAccounts.map((account: any) => {
                  const isSelected = selectedPlatforms.some(
                    p => p.platform_config.account_id === account.id
                  );
                  const publishedPlatformPosts = post?.platform_posts?.filter((pp: any) => 
                    pp.social_account_id === account.id && 
                    pp.platform?.toLowerCase() === 'twitter' &&
                    pp.status === 'PUBLISHED'
                  ) || [];

                  return (
                    <div key={account.id} className="border rounded-lg p-4 mt-2 hover:bg-gray-50">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <input
                            type="checkbox"
                            checked={isSelected}
                            onChange={() => togglePlatform(account.id, 'twitter')}
                            className="w-4 h-4"
                          />
                          <div className="flex items-center gap-3">
                            {account.account_metadata?.profile_info?.profile_picture_url && (
                              <img 
                                src={account.account_metadata.profile_info.profile_picture_url} 
                                alt={account.display_name || account.username}
                                className="w-8 h-8 rounded-full object-cover"
                              />
                            )}
                            <div>
                              <div className="flex items-center gap-2">
                                <span className="font-medium">@{account.username}</span>
                                {account.account_metadata?.profile_info?.verified && (
                                  <span className="text-blue-500 text-sm">✓</span>
                                )}
                              </div>
                              {account.account_metadata?.statistics?.follower_count && (
                                <p className="text-xs text-gray-500">
                                  {account.account_metadata.statistics.follower_count.toLocaleString()} followers
                                </p>
                              )}
                              <p className="text-xs text-gray-500">Twitter Account</p>
                            </div>
                          </div>
                        </div>
                        {publishedPlatformPosts.length > 0 && (
                          <div className="flex items-center gap-1 text-xs text-green-600">
                            <CheckCircle className="w-4 h-4" />
                            <span>Published</span>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}

            {(!socialAccounts || socialAccounts.length === 0) && (
              <div className="text-center py-8">
                <p className="text-gray-600 mb-4">No social accounts connected</p>
                <Link href="/social-accounts">
                  <Button variant="outline">Connect Social Accounts</Button>
                </Link>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Selected Platforms Summary */}
        {selectedPlatforms.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Selected Platforms ({selectedPlatforms.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {selectedPlatforms.map((platform, index) => {
                  const account = socialAccounts?.find((acc: any) => acc.id === platform.platform_config.account_id);
                  const facebookConfig = platform.platform_config.type === 'facebook' 
                    ? platform.platform_config as FacebookPlatformConfig 
                    : null;
                  const platformPages = facebookConfig?.page_ids?.length || 0;
                  
                  // Check if published
                  const publishedPlatformPosts = post?.platform_posts?.filter((pp: any) => 
                    pp.social_account_id === account?.id && 
                    pp.platform?.toLowerCase() === platform.platform.toLowerCase() &&
                    pp.status === 'PUBLISHED'
                  ) || [];
                  
                  return (
                    <div key={index} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                      <div className="flex items-center gap-2">
                        <span className="font-medium capitalize">{platform.platform}</span>
                        <span className="text-gray-600">•</span>
                        <span>{account?.display_name || account?.username}</span>
                        {publishedPlatformPosts.length > 0 && (
                          <Badge variant="outline" className="text-green-600 border-green-600">
                            <CheckCircle className="w-3 h-3 mr-1" />
                            Published
                          </Badge>
                        )}
                      </div>
                      <div className="text-sm text-gray-500">
                        {platform.platform === 'facebook' && platformPages > 0 && (
                          <span>{platformPages} page{platformPages !== 1 ? 's' : ''}</span>
                        )}
                        {platform.platform === 'instagram' && (
                          <span>Business account</span>
                        )}
                        {platform.platform === 'twitter' && (
                          <span>Twitter account</span>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Media Upload */}
        <Card>
          <CardHeader>
            <CardTitle>Media Files</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="media">Upload Images/Videos</Label>
              <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                <Upload className="w-8 h-8 mx-auto mb-2 text-gray-400" />
                <p className="text-gray-600 mb-2">Drag files here or click to browse</p>
                <Input
                  id="media"
                  type="file"
                  multiple
                  accept="image/*,video/*"
                  onChange={handleFileSelect}
                  className="hidden"
                />
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => document.getElementById('media')?.click()}
                >
                  Choose Files
                </Button>
              </div>
            </div>

            {/* Selected Files */}
            {selectedFiles.length > 0 && (
              <div>
                <div className="flex justify-between items-center mb-2">
                  <Label>Selected Files ({selectedFiles.length})</Label>
                  <Button
                    type="button"
                    size="sm"
                    onClick={uploadFiles}
                    disabled={uploadMedia.isPending}
                  >
                    {uploadMedia.isPending ? 'Uploading...' : 'Upload Files'}
                  </Button>
                </div>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                  {selectedFiles.map((file, index) => (
                    <div key={index} className="relative border rounded p-2">
                      <p className="text-sm truncate">{file.name}</p>
                      <p className="text-xs text-gray-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        className="absolute top-1 right-1 p-1 h-auto"
                        onClick={() => removeFile(index)}
                      >
                        <X className="w-3 h-3" />
                      </Button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Uploaded Media */}
            {uploadedMedia.length > 0 && (
              <div>
                <Label>Uploaded Media ({uploadedMedia.length})</Label>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-2 mt-2">
                  {uploadedMedia.map((media, index) => {
                    const uniqueKey = media.file_id || `media-${index}`;
                    return (
                      <div key={uniqueKey} className="relative aspect-square rounded-lg overflow-hidden border group bg-green-50">
                        {media.media_type === 'image' ? (
                          <img 
                            src={media.file_url} 
                            alt={media.file_name || 'Media'} 
                            className="w-full h-full object-cover"
                            onError={(e) => {
                              const img = e.target as HTMLImageElement;
                              if (!img.src.startsWith('data:')) {
                                img.src = 'data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'100\' height=\'100\'%3E%3Crect fill=\'%23ddd\' width=\'100\' height=\'100\'/%3E%3Ctext fill=\'%23999\' font-family=\'sans-serif\' font-size=\'12\' x=\'50%25\' y=\'50%25\' text-anchor=\'middle\' dominant-baseline=\'middle\'%3EImage%3C/text%3E%3C/svg%3E';
                              }
                            }}
                          />
                        ) : (
                          <div className="w-full h-full bg-gray-100 flex items-center justify-center">
                            <span className="text-xs text-gray-500">Video</span>
                          </div>
                        )}
                        <div className="absolute top-1 right-1 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            className="bg-white p-1 h-auto"
                            onClick={() => window.open(media.file_url, '_blank')}
                            title="View media"
                          >
                            <Eye className="w-3 h-3" />
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            className="bg-white p-1 h-auto"
                            onClick={() => removeUploadedMedia(index)}
                            title="Remove media"
                          >
                            <X className="w-3 h-3" />
                          </Button>
                        </div>
                        {media.file_name && (
                          <div className="absolute bottom-0 left-0 right-0 bg-black/70 text-white text-xs p-1.5 truncate pointer-events-none" title={media.file_name}>
                            {media.file_name}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Submit */}
        <div className="flex gap-4">
          <Link href="/posts">
            <Button type="button" variant="outline">
              Cancel
            </Button>
          </Link>
          <Button
            type="submit"
            disabled={updatePost.isPending}
            className="bg-orange-500 hover:bg-orange-600"
          >
            <Save className="w-4 h-4 mr-2" />
            {updatePost.isPending ? 'Saving...' : 'Save Changes'}
          </Button>
        </div>
      </form>
    </div>
  );
}
