export type SupportedLanguage =
  | 'auto'
  | 'bn-BD'
  | 'en-US'
  | 'en-GB'
  | 'hi-IN'
  | 'ar'
  | 'zh-CN'
  | 'ja-JP'
  | 'es'

export interface ChatRequest {
  message: string
  preferred_language: SupportedLanguage
}

export interface ChatResponse {
  answer: string
  requested_language: string
  detected_language: string
  success: boolean
}

export interface ComplaintConfirmationRequest {
  phone_number: string
  category: string
  description: string
}

export interface ComplaintConfirmationResponse {
  success: boolean
  confirmation_token: string
  expires_at: string
  expires_in_minutes: number
  message: string
}

export interface ComplaintSubmissionRequest {
  confirmation_token: string
  phone_number: string
  category: string
  description: string
}

export interface ComplaintSubmissionResponse {
  success: boolean
  message: string
  complaint: Record<string, unknown> | null
}

export interface ApiErrorResponse {
  success?: boolean
  error?: {
    code?: string
    message?: string
  }
  detail?: string
  request_id?: string
}

export interface HealthResponse {
  status: string
}

export interface InfoResponse {
  version?: string
  service?: string
  [key: string]: unknown
}
