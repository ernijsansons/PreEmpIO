// Error handling utilities for the dashboard

export interface ApiError {
  message: string
  code?: string
  status?: number
  details?: any
  timestamp: string
}

export interface ErrorContext {
  component?: string
  action?: string
  userId?: string
  sessionId?: string
  url?: string
}

export class DashboardError extends Error {
  public code: string
  public status: number
  public context: ErrorContext
  public timestamp: string

  constructor(
    message: string,
    code: string = 'UNKNOWN_ERROR',
    status: number = 500,
    context: ErrorContext = {}
  ) {
    super(message)
    this.name = 'DashboardError'
    this.code = code
    this.status = status
    this.context = context
    this.timestamp = new Date().toISOString()
  }
}

export class NetworkError extends DashboardError {
  constructor(message: string = 'Network connection failed', context?: ErrorContext) {
    super(message, 'NETWORK_ERROR', 0, context)
    this.name = 'NetworkError'
  }
}

export class ValidationError extends DashboardError {
  constructor(message: string, context?: ErrorContext) {
    super(message, 'VALIDATION_ERROR', 400, context)
    this.name = 'ValidationError'
  }
}

export class AuthenticationError extends DashboardError {
  constructor(message: string = 'Authentication required', context?: ErrorContext) {
    super(message, 'AUTHENTICATION_ERROR', 401, context)
    this.name = 'AuthenticationError'
  }
}

export class RateLimitError extends DashboardError {
  constructor(message: string = 'Rate limit exceeded', context?: ErrorContext) {
    super(message, 'RATE_LIMIT_ERROR', 429, context)
    this.name = 'RateLimitError'
  }
}

// Error handler for API calls
export async function handleApiCall<T>(
  apiCall: () => Promise<T>,
  context: ErrorContext = {}
): Promise<{ data: T | null; error: ApiError | null }> {
  try {
    const data = await apiCall()
    return { data, error: null }
  } catch (error) {
    const apiError = createApiError(error, context)
    logError(apiError, context)
    return { data: null, error: apiError }
  }
}

// Create standardized API error
export function createApiError(error: any, context: ErrorContext = {}): ApiError {
  if (error instanceof DashboardError) {
    return {
      message: error.message,
      code: error.code,
      status: error.status,
      details: error.context,
      timestamp: error.timestamp
    }
  }

  if (error instanceof TypeError && error.message.includes('fetch')) {
    return {
      message: 'Network connection failed. Please check your internet connection.',
      code: 'NETWORK_ERROR',
      status: 0,
      details: { originalError: error.message },
      timestamp: new Date().toISOString()
    }
  }

  if (error.name === 'AbortError') {
    return {
      message: 'Request was cancelled',
      code: 'REQUEST_CANCELLED',
      status: 0,
      details: { originalError: error.message },
      timestamp: new Date().toISOString()
    }
  }

  // Handle fetch response errors
  if (error.status) {
    const statusMessages: Record<number, string> = {
      400: 'Invalid request. Please check your input.',
      401: 'Authentication required. Please log in again.',
      403: 'Access denied. You don\'t have permission for this action.',
      404: 'Resource not found.',
      429: 'Too many requests. Please wait a moment and try again.',
      500: 'Server error. Please try again later.',
      502: 'Bad gateway. Please try again later.',
      503: 'Service unavailable. Please try again later.',
      504: 'Gateway timeout. Please try again later.'
    }

    return {
      message: statusMessages[error.status] || `HTTP ${error.status} error`,
      code: `HTTP_${error.status}`,
      status: error.status,
      details: { originalError: error.message },
      timestamp: new Date().toISOString()
    }
  }

  return {
    message: error.message || 'An unexpected error occurred',
    code: 'UNKNOWN_ERROR',
    status: 500,
    details: { originalError: error },
    timestamp: new Date().toISOString()
  }
}

// Log error to external service
export function logError(error: ApiError, context: ErrorContext = {}) {
  // In production, send to error tracking service (Sentry, LogRocket, etc.)
  const errorLog = {
    ...error,
    context: {
      ...context,
      userAgent: typeof window !== 'undefined' ? window.navigator.userAgent : 'server',
      url: typeof window !== 'undefined' ? window.location.href : 'server',
      timestamp: new Date().toISOString()
    }
  }

  console.group('🚨 Dashboard Error')
  console.error('Error:', errorLog)
  console.groupEnd()

  // Example: Send to external service
  // if (process.env.NODE_ENV === 'production') {
  //   Sentry.captureException(new Error(error.message), {
  //     extra: errorLog
  //   })
  // }
}

// Retry logic for failed API calls
export async function retryApiCall<T>(
  apiCall: () => Promise<T>,
  maxRetries: number = 3,
  delay: number = 1000,
  context: ErrorContext = {}
): Promise<T> {
  let lastError: any

  for (let attempt = 1; attempt <= maxRetries; attempt++) {
    try {
      return await apiCall()
    } catch (error) {
      lastError = error
      
      // Don't retry on certain errors
      if (error instanceof AuthenticationError || error instanceof ValidationError) {
        throw error
      }

      if (attempt === maxRetries) {
        break
      }

      // Exponential backoff
      const backoffDelay = delay * Math.pow(2, attempt - 1)
      await new Promise(resolve => setTimeout(resolve, backoffDelay))
    }
  }

  throw lastError
}

// Error recovery strategies
export const errorRecoveryStrategies = {
  network: {
    retry: true,
    maxRetries: 3,
    showUserMessage: true,
    userMessage: 'Connection lost. Retrying...'
  },
  authentication: {
    retry: false,
    redirectToLogin: true,
    showUserMessage: true,
    userMessage: 'Please log in again.'
  },
  validation: {
    retry: false,
    showUserMessage: true,
    userMessage: 'Please check your input and try again.'
  },
  rateLimit: {
    retry: true,
    maxRetries: 1,
    delay: 5000,
    showUserMessage: true,
    userMessage: 'Too many requests. Please wait a moment.'
  },
  server: {
    retry: true,
    maxRetries: 2,
    showUserMessage: true,
    userMessage: 'Server error. Please try again.'
  }
}

// Get user-friendly error message
export function getUserFriendlyMessage(error: ApiError): string {
  const messages: Record<string, string> = {
    NETWORK_ERROR: 'Connection failed. Please check your internet connection.',
    AUTHENTICATION_ERROR: 'Please log in again to continue.',
    VALIDATION_ERROR: 'Please check your input and try again.',
    RATE_LIMIT_ERROR: 'Too many requests. Please wait a moment and try again.',
    REQUEST_CANCELLED: 'Request was cancelled.',
    HTTP_404: 'The requested resource was not found.',
    HTTP_500: 'Server error. Please try again later.',
    HTTP_502: 'Service temporarily unavailable. Please try again later.',
    HTTP_503: 'Service is currently down for maintenance.',
    HTTP_504: 'Request timed out. Please try again.'
  }

  return messages[error.code] || error.message || 'An unexpected error occurred.'
}

// Check if error is recoverable
export function isRecoverableError(error: ApiError): boolean {
  const nonRecoverableCodes = ['AUTHENTICATION_ERROR', 'VALIDATION_ERROR']
  return !nonRecoverableCodes.includes(error.code)
}

// Error boundary fallback component
export function ErrorFallback({ error, resetError }: { error: ApiError; resetError: () => void }) {
  return (
    <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
      <div className="flex items-start space-x-3">
        <div className="flex-shrink-0">
          <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
          </svg>
        </div>
        <div className="flex-1">
          <h3 className="text-sm font-medium text-red-800">
            {getUserFriendlyMessage(error)}
          </h3>
          {isRecoverableError(error) && (
            <button
              onClick={resetError}
              className="mt-2 text-sm text-red-600 hover:text-red-500 font-medium"
            >
              Try again
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
