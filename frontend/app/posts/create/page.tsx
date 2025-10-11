'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowLeft, Upload, X, Calendar, Hash, Eye } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { useCreatePost, useUploadMultipleMedia, useGetUserSocialAccounts, useGetUserFacebookPages, useSyncFacebookPages } from '@/services';
import { CreatePostRequest, MediaFile, PlatformTarget, FacebookPlatformConfig } from '@/types/post';
import { SocialPlatform } from '@/types/social-account';
import { toast } from 'sonner';
import Link from 'next/link';

export default function CreatePostPage() {
  const router = useRouter();
  const [formData, setFormData] = useState({
    title: '',
    content: '',
    caption: '',
    hashtags: '',
    scheduledAt: '',
  });
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [uploadedMedia, setUploadedMedia] = useState<MediaFile[]>([]);
  const [selectedPlatforms, setSelectedPlatforms] = useState<PlatformTarget[]>([]);

  const createPost = useCreatePost();
  const uploadMedia = useUploadMultipleMedia();
  const { data: socialAccounts } = useGetUserSocialAccounts();
  const { data: facebookPages, isLoading: pagesLoading, error: pagesError, refetch: refetchPages } = useGetUserFacebookPages();
  const syncPages = useSyncFacebookPages();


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
        } else if (platform === 'instagram') {
          platformConfig = { type: 'instagram' as const, account_id: accountId };
        } else if (platform === 'twitter') {
          platformConfig = { type: 'twitter' as const, account_id: accountId };
        } else {
          platformConfig = { type: 'instagram' as const, account_id: accountId }; // fallback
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

    // Validate Facebook platforms have pages selected (if platforms are selected)
    if (selectedPlatforms.length > 0) {
      const facebookPlatforms = selectedPlatforms.filter(p => p.platform === 'facebook');
      const facebookWithoutPages = facebookPlatforms.filter(p => {
        const config = p.platform_config as FacebookPlatformConfig;
        return !config.page_ids || config.page_ids.length === 0;
      });

      if (facebookWithoutPages.length > 0) {
        toast.error('Please select at least one Facebook page for Facebook posts');
        return;
      }
    }

    // Upload files first if any and collect the results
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
        setUploadedMedia(allMediaFiles);
        setSelectedFiles([]);
        toast.success(`${uploadResults.length} files uploaded successfully`);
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

    const postData: CreatePostRequest = {
      title: formData.title,
      content: formData.content,
      caption: formData.caption || undefined,
      hashtags,
      platforms: selectedPlatforms.length > 0 ? selectedPlatforms : undefined, // Optional - can be added later
      media_files: allMediaFiles.length > 0 ? allMediaFiles : undefined,
      scheduled_at: formData.scheduledAt || undefined,
    };

    try {
      await createPost.mutateAsync(postData);
      toast.success('Post created successfully!');
      router.push('/posts');
    } catch (error) {
      toast.error('Failed to create post');
    }
  };

  const facebookAccounts = socialAccounts?.filter((account: any) => account.platform === SocialPlatform.FACEBOOK);
  const instagramAccounts = socialAccounts?.filter((account: any) => account.platform === SocialPlatform.INSTAGRAM);
  const twitterAccounts = socialAccounts?.filter((account: any) => account.platform === SocialPlatform.TWITTER);

  return (
    <div className="p-6 max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link href="/posts">
          <Button variant="outline" size="sm">
            <ArrowLeft className="w-4 h-4" />
          </Button>
        </Link>
        <div>
          <h1 className="text-3xl font-bold">Create Post</h1>
          <p className="text-gray-600 mt-1">Create and schedule your social media content</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Basic Information */}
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

            <div>
              <Label htmlFor="scheduledAt">
                <Calendar className="w-4 h-4 inline mr-1" />
                Schedule Post (Optional)
              </Label>
              <Input
                id="scheduledAt"
                type="datetime-local"
                value={formData.scheduledAt}
                onChange={(e) => handleInputChange('scheduledAt', e.target.value)}
                min={new Date().toISOString().slice(0, 16)}
              />
              <p className="text-sm text-gray-500 mt-1">Leave empty to publish immediately</p>
            </div>
          </CardContent>
        </Card>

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
                  {uploadedMedia.map((media, index) => (
                    <div key={index} className="relative border rounded p-2 bg-green-50">
                      <p className="text-sm truncate">{media.file_name}</p>
                      <p className="text-xs text-gray-500">{media.media_type}</p>
                      <div className="flex gap-1 absolute top-1 right-1">
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          className="p-1 h-auto"
                          onClick={() => window.open(media.file_url, '_blank')}
                          title="View media"
                        >
                          <Eye className="w-3 h-3" />
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          className="p-1 h-auto"
                          onClick={() => removeUploadedMedia(index)}
                          title="Remove media"
                        >
                          <X className="w-3 h-3" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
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
                          // Sync pages for the first Facebook account
                          const result = await syncPages.mutateAsync(facebookAccounts[0].id);

                          // Force refetch the pages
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
                        <div className="text-xs text-gray-500">
                          {accountPages.length} pages available
                        </div>
                      </div>

                      {isSelected && (
                        <div className="mt-2 pl-6">
                          <Label className="text-sm">Select Facebook Pages:</Label>
                          {pagesLoading ? (
                            <div className="text-sm text-gray-500 mt-1">Loading pages...</div>
                          ) : accountPages.length > 0 ? (
                            <div className="space-y-2 mt-2">
                              {accountPages.map((page: any) => (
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
                                        </div>
                                        {page.category && (
                                          <p className="text-sm text-gray-600">{page.category}</p>
                                        )}
                                        <div className="flex items-center gap-4 text-xs text-gray-500 mt-1">
                                          {page.fan_count !== null && (
                                            <span>{page.fan_count.toLocaleString()} followers</span>
                                          )}
                                          {page.username && (
                                            <span>@{page.username}</span>
                                          )}
                                        </div>
                                      </div>
                                    </div>
                                  </label>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div className="bg-yellow-50 border border-yellow-200 rounded p-3 mt-2">
                              <div className="text-sm text-yellow-800">
                                <strong>⚠️ No Facebook pages found</strong>
                              </div>
                              <div className="text-xs text-yellow-700 mt-1">
                                • Make sure you have admin access to Facebook pages<br />
                                • Try clicking &quot;Sync Pages&quot; to refresh<br />
                                • You need at least one page to post to Facebook
                              </div>
                            </div>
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
              <div>
                <Label className="text-base font-semibold">Instagram</Label>
                {instagramAccounts.map((account: any) => {
                  const isSelected = selectedPlatforms.some(p => p.platform_config.account_id === account.id);

                  return (
                    <div key={account.id} className="border rounded-lg p-4 mt-2 hover:bg-gray-50">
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

                  return (
                    <div key={account.id} className="border rounded-lg p-4 mt-2 hover:bg-gray-50">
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
                            {account.account_metadata?.statistics?.followers_count && (
                              <p className="text-xs text-gray-500">
                                {account.account_metadata.statistics.followers_count.toLocaleString()} followers
                              </p>
                            )}
                            <p className="text-xs text-gray-500">Twitter Account</p>
                          </div>
                        </div>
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

                  return (
                    <div key={index} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                      <div className="flex items-center gap-2">
                        <span className="font-medium capitalize">{platform.platform}</span>
                        <span className="text-gray-600">•</span>
                        <span>{account?.display_name || account?.username}</span>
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

        {/* Submit */}
        <div className="flex gap-4">
          <Link href="/posts">
            <Button type="button" variant="outline">
              Cancel
            </Button>
          </Link>
          <Button
            type="submit"
            disabled={createPost.isPending}
            className="bg-orange-500 hover:bg-orange-600"
          >
            {createPost.isPending ? 'Creating...' : 'Create Post'}
          </Button>
        </div>
      </form>
    </div>
  );
}
