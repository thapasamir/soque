/**
 * Centralized user-facing messages
 * Ensures consistent messaging across the application
 */

export const MESSAGES = {
    // Success messages
    SUCCESS: {
        POST_CREATED: 'Post created successfully',
        POST_UPDATED: 'Post updated successfully',
        POST_DELETED: 'Post deleted successfully',
        MEDIA_UPLOADED: 'Media uploaded successfully',
        MEMBER_INVITED: 'Member invited successfully',
        ROLE_UPDATED: 'Role updated successfully',
        INVITATION_ACCEPTED: 'Invitation accepted successfully',
        INVITATION_REJECTED: 'Invitation rejected successfully',
        PAGES_SYNCED: 'Facebook pages synced successfully',
    },

    // Error messages
    ERROR: {
        GENERIC: 'Something went wrong. Please try again.',
        NETWORK: 'Network error. Please check your connection.',
        UNAUTHORIZED: 'You are not authorized to perform this action.',
        NOT_FOUND: 'The requested resource was not found.',
        VALIDATION: 'Please check your input and try again.',
        UPLOAD_FAILED: 'Failed to upload files',
        USER_NOT_FOUND: 'User not found',
        ALREADY_MEMBER: 'User is already a member of this organization',
        MISSING_FIELDS: 'Please fill in all required fields',
        INVALID_EMAIL: 'Please enter a valid email address',
    },

    // Info messages
    INFO: {
        LOADING: 'Loading...',
        PROCESSING: 'Processing...',
        REDIRECTING: 'Redirecting...',
        NO_RESULTS: 'No results found',
        EMPTY_STATE: 'Nothing to show yet',
    },

    // OAuth messages
    OAUTH: {
        CONNECTING: 'Connecting your account...',
        SUCCESS: 'Account connected successfully!',
        FAILED: 'Failed to connect account',
        REDIRECTING: 'Redirecting you back to social accounts...',
        MISSING_PARAMS: 'Missing required OAuth parameters',
        PLATFORM_ERROR: 'Unable to determine platform from callback',
    },
} as const;
