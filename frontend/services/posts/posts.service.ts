import apiClient from '@/lib/api-client';
import { apiRequest } from '@/lib/api-error-handler';
import {
  Post,
  CreatePostRequest,
  UpdatePostRequest,
  PostQueryParams,
  PostListResponse,
  PostPublishResponse,
  PostStatsResponse,
  MediaUploadResponse,
} from '@/types/post';

/**
 * Posts Service
 * Handles all post-related API calls
 */
export class PostsService {
  private static readonly BASE_PATH = '/posts';
  private static readonly MEDIA_PATH = '/media';

  /**
   * Get all posts with optional filters
   */
  static async getPosts(params?: PostQueryParams): Promise<PostListResponse> {
    return apiRequest<PostListResponse>(
      () => apiClient.get(this.BASE_PATH, { params })
    );
  }

  /**
   * Get single post by ID
   */
  static async getPost(postId: number): Promise<Post> {
    return apiRequest<Post>(
      () => apiClient.get(`${this.BASE_PATH}/${postId}`)
    );
  }

  /**
   * Create new post
   */
  static async createPost(data: CreatePostRequest): Promise<Post> {
    return apiRequest<Post>(
      () => apiClient.post(this.BASE_PATH, data),
      { successMessage: 'Post created successfully', showSuccessToast: true }
    );
  }

  /**
   * Update existing post
   */
  static async updatePost(postId: number, data: UpdatePostRequest): Promise<Post> {
    return apiRequest<Post>(
      () => apiClient.put(`${this.BASE_PATH}/${postId}`, data),
      { successMessage: 'Post updated successfully', showSuccessToast: true }
    );
  }

  /**
   * Delete post
   */
  static async deletePost(postId: number): Promise<void> {
    return apiRequest<void>(
      () => apiClient.delete(`${this.BASE_PATH}/${postId}`),
      { successMessage: 'Post deleted successfully', showSuccessToast: true }
    );
  }

  /**
   * Publish post immediately (queued in background)
   */
  static async publishPost(postId: number): Promise<PostPublishResponse> {
    return apiRequest<PostPublishResponse>(
      () => apiClient.post(`${this.BASE_PATH}/${postId}/publish`),
      { 
        successMessage: 'Post publishing queued', 
        showSuccessToast: true
      }
    );
  }

  /**
   * Get post statistics summary
   * @param days - Number of days to look back (e.g., 7, 30, 90)
   * @param startDate - Start date for custom range (ISO string)
   * @param endDate - End date for custom range (ISO string)
   * @param platform - Platform filter ('all', 'facebook', 'instagram', 'twitter')
   */
  static async getPostStats(days?: number, startDate?: string, endDate?: string, platform?: string): Promise<PostStatsResponse> {
    const params: Record<string, string> = {};
    if (days) params.days = days.toString();
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;
    if (platform) params.platform = platform;
    
    return apiRequest<PostStatsResponse>(
      () => apiClient.get(`${this.BASE_PATH}/stats/summary`, { params })
    );
  }

  /**
   * Upload single media file
   */
  static async uploadMedia(file: File): Promise<MediaUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);

    return apiRequest<MediaUploadResponse>(
      () => apiClient.post(`${this.MEDIA_PATH}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      }),
      { successMessage: 'Media uploaded successfully', showSuccessToast: true }
    );
  }

  /**
   * Upload multiple media files
   */
  static async uploadMultipleMedia(files: File[]): Promise<MediaUploadResponse[]> {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    return apiRequest<MediaUploadResponse[]>(
      () => apiClient.post(`${this.MEDIA_PATH}/upload/multiple`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      }),
      { successMessage: 'Media files uploaded successfully', showSuccessToast: true }
    );
  }

  /**
   * Delete media file
   */
  static async deleteMedia(fileId: string): Promise<void> {
    return apiRequest<void>(
      () => apiClient.delete(`${this.MEDIA_PATH}/${fileId}`),
      { successMessage: 'Media deleted successfully', showSuccessToast: true }
    );
  }
}

export default PostsService;

