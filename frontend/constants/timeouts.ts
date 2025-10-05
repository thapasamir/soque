/**
 * Centralized timeout constants
 * Use these instead of magic numbers throughout the application
 */

export const TIMEOUTS = {
    /** OAuth redirect delay after successful connection */
    OAUTH_REDIRECT_DELAY: 2000,

    /** Default API request timeout */
    API_REQUEST_TIMEOUT: 30000,

    /** Debounce delay for search inputs */
    SEARCH_DEBOUNCE: 300,

    /** Toast notification auto-dismiss duration */
    TOAST_DURATION: 3000,

    /** Polling interval for status checks */
    POLLING_INTERVAL: 5000,
} as const;

/**
 * React Query stale time constants
 */
export const STALE_TIME = {
    /** Short-lived data (1 minute) */
    SHORT: 1 * 60 * 1000,

    /** Medium-lived data (5 minutes) */
    MEDIUM: 5 * 60 * 1000,

    /** Long-lived data (15 minutes) */
    LONG: 15 * 60 * 1000,

    /** Rarely changing data (1 hour) */
    VERY_LONG: 60 * 60 * 1000,
} as const;
