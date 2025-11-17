/**
 * Global error handling utilities.
 */
import { AxiosError } from 'axios';

export interface ApiError {
  message: string;
  statusCode?: number;
  details?: any;
}

/**
 * Extract error message from API error.
 */
export function extractErrorMessage(error: unknown): string {
  if (error instanceof AxiosError) {
    if (error.response) {
      // Server responded with error
      const data = error.response.data as any;
      return data?.detail || data?.message || `HTTP ${error.response.status}: ${error.response.statusText}`;
    } else if (error.request) {
      // Request made but no response
      return 'Network error: Unable to connect to server';
    } else {
      // Error in request setup
      return error.message || 'Request error';
    }
  } else if (error instanceof Error) {
    return error.message;
  } else if (typeof error === 'string') {
    return error;
  } else {
    return 'An unknown error occurred';
  }
}

/**
 * Extract API error details.
 */
export function extractApiError(error: unknown): ApiError {
  if (error instanceof AxiosError) {
    return {
      message: extractErrorMessage(error),
      statusCode: error.response?.status,
      details: error.response?.data,
    };
  } else if (error instanceof Error) {
    return {
      message: error.message,
    };
  } else if (typeof error === 'string') {
    return {
      message: error,
    };
  } else {
    return {
      message: 'An unknown error occurred',
    };
  }
}

/**
 * Check if error is retryable.
 */
export function isRetryableError(error: unknown): boolean {
  if (error instanceof AxiosError) {
    const status = error.response?.status;
    // Retry on network errors and 5xx server errors
    return !status || (status >= 500 && status < 600);
  }
  return false;
}

/**
 * Retry function with exponential backoff.
 */
export async function retryWithBackoff<T>(
  fn: () => Promise<T>,
  maxRetries: number = 3,
  initialDelay: number = 1000
): Promise<T> {
  let lastError: unknown;

  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      return await fn();
    } catch (error) {
      lastError = error;

      if (attempt < maxRetries && isRetryableError(error)) {
        const delay = initialDelay * Math.pow(2, attempt);
        await new Promise((resolve) => setTimeout(resolve, delay));
        continue;
      }

      throw error;
    }
  }

  throw lastError;
}



