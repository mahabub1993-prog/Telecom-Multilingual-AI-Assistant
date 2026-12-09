import type {
  ApiErrorResponse,
  ChatRequest,
  ChatResponse,
  ComplaintConfirmationRequest,
  ComplaintConfirmationResponse,
  ComplaintSubmissionRequest,
  ComplaintSubmissionResponse,
  HealthResponse,
  InfoResponse,
} from '@/types/api'

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? ''
).replace(/\/$/, '')

export class ApiError extends Error {
  status: number
  code?: string
  requestId?: string

  constructor(
    message: string,
    status: number,
    code?: string,
    requestId?: string,
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.requestId = requestId
  }
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  let response: Response

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    })
  } catch {
    throw new ApiError(
      'Unable to connect to the server. Please check your connection and try again.',
      0,
      'NETWORK_ERROR',
    )
  }

  const data: unknown = await response.json().catch(() => null)

  if (!response.ok) {
    const errorData = data as ApiErrorResponse | null

    throw new ApiError(
      errorData?.error?.message ??
        errorData?.detail ??
        `Request failed with status ${response.status}.`,
      response.status,
      errorData?.error?.code,
      errorData?.request_id ??
        response.headers.get('X-Request-ID') ??
        undefined,
    )
  }

  return data as T
}

export const api = {
  chat: (payload: ChatRequest) =>
    request<ChatResponse>('/api/v1/chat/', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  confirmComplaint: (payload: ComplaintConfirmationRequest) =>
    request<ComplaintConfirmationResponse>(
      '/api/v1/complaints/confirmation',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
    ),

  submitComplaint: (payload: ComplaintSubmissionRequest) =>
    request<ComplaintSubmissionResponse>(
      '/api/v1/complaints/submit',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
    ),

  health: () =>
    request<HealthResponse>('/health', {
      method: 'GET',
    }),

  info: () =>
    request<InfoResponse>('/info', {
      method: 'GET',
    }),
}
