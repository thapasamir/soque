import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  CreatePostRequest,
  UpdatePostRequest,
  PostQueryParams,
} from '@/types/post';
import { PostsService } from './posts.service';

// Query keys
export const POST_KEYS = {
  all: ['posts'] as const,
  lists: () => [...POST_KEYS.all, 'list'] as const,
  list: (params?: PostQueryParams) => [...POST_KEYS.lists(), params] as const,
  details: () => [...POST_KEYS.all, 'detail'] as const,
  detail: (id: number) => [...POST_KEYS.details(), id] as const,
  stats: () => [...POST_KEYS.all, 'stats'] as const,
};

/**
 * Hook to get posts with filters
 */
export const useGetPosts = (params?: PostQueryParams) => {
  return useQuery({
    queryKey: POST_KEYS.list(params),
    queryFn: () => PostsService.getPosts(params),
  });
};

/**
 * Hook to get single post
 */
export const useGetPost = (postId: number) => {
  return useQuery({
    queryKey: POST_KEYS.detail(postId),
    queryFn: () => PostsService.getPost(postId),
    enabled: !!postId,
  });
};

/**
 * Hook to create post
 */
export const useCreatePost = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreatePostRequest) => PostsService.createPost(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: POST_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: POST_KEYS.stats() });
    },
  });
};

/**
 * Hook to update post
 */
export const useUpdatePost = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ postId, data }: { postId: number; data: UpdatePostRequest }) =>
      PostsService.updatePost(postId, data),
    onSuccess: (_, { postId }) => {
      queryClient.invalidateQueries({ queryKey: POST_KEYS.detail(postId) });
      queryClient.invalidateQueries({ queryKey: POST_KEYS.lists() });
    },
  });
};

/**
 * Hook to delete post
 */
export const useDeletePost = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (postId: number) => PostsService.deletePost(postId),
    onSuccess: async (_, postId) => {
      // Remove the deleted post's detail query
      queryClient.removeQueries({ queryKey: POST_KEYS.detail(postId) });
      // Invalidate and refetch all post lists
      await queryClient.invalidateQueries({ queryKey: POST_KEYS.lists() });
      // Refetch to ensure immediate UI update
      await queryClient.refetchQueries({ queryKey: POST_KEYS.lists() });
      // Invalidate stats
      queryClient.invalidateQueries({ queryKey: POST_KEYS.stats() });
    },
  });
};

/**
 * Hook to publish post
 */
export const usePublishPost = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (postId: number) => PostsService.publishPost(postId),
    onSuccess: (response, postId) => {
      queryClient.invalidateQueries({ queryKey: POST_KEYS.detail(postId) });
      queryClient.invalidateQueries({ queryKey: POST_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: POST_KEYS.stats() });
      
      return response;
    },
  });
};

/**
 * Hook to get post statistics
 */
export const useGetPostStats = (days?: number, startDate?: string, endDate?: string, platform?: string) => {
  return useQuery({
    queryKey: [...POST_KEYS.stats(), days, startDate, endDate, platform],
    queryFn: () => PostsService.getPostStats(days, startDate, endDate, platform),
  });
};

/**
 * Hook to upload single media file
 */
export const useUploadMedia = () => {
  return useMutation({
    mutationFn: (file: File) => PostsService.uploadMedia(file),
  });
};

/**
 * Hook to upload multiple media files
 */
export const useUploadMultipleMedia = () => {
  return useMutation({
    mutationFn: (files: File[]) => PostsService.uploadMultipleMedia(files),
  });
};

/**
 * Hook to delete media file
 */
export const useDeleteMedia = () => {
  return useMutation({
    mutationFn: (fileId: string) => PostsService.deleteMedia(fileId),
  });
};

