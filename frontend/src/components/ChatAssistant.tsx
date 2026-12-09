import { useEffect, useRef, useState } from 'react'
import {
  Bot,
  Check,
  ChevronDown,
  CircleAlert,
  Clock,
  Languages,
  LoaderCircle,
  MessageSquare,
  Send,
  Sparkles,
  Trash2,
  User,
  Wifi,
} from 'lucide-react'
import { api, ApiError } from '@/services/api'
import type { SupportedLanguage } from '@/types/api'

type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  time: string
  language?: string
}

const STORAGE_KEY = 'telecom-ai-chat-history'

const languages: { value: SupportedLanguage; label: string }[] = [
  { value: 'auto', label: 'Auto Detect' },
  { value: 'bn-BD', label: 'বাংলা (Bangla)' },
  { value: 'en-US', label: 'English (US)' },
  { value: 'en-GB', label: 'English (UK)' },
  { value: 'hi-IN', label: 'हिन्दी (Hindi)' },
  { value: 'ar', label: 'العربية (Arabic)' },
  { value: 'zh-CN', label: '中文 (Chinese)' },
  { value: 'ja-JP', label: '日本語 (Japanese)' },
  { value: 'es', label: 'Español (Spanish)' },
]

const suggestions = [
  'My mobile internet is very slow. How can I fix it?',
  'How can I check my remaining data balance?',
  'Why is my SIM card not working?',
  'আমার মোবাইল ইন্টারনেট কাজ করছে না। কী করব?',
]

function createId() {
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`
}

function getTime() {
  return new Intl.DateTimeFormat('en', {
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date())
}

function loadHistory(): ChatMessage[] {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (!saved) return []

    const parsed: unknown = JSON.parse(saved)
    if (!Array.isArray(parsed)) return []

    return parsed.filter(
      (item): item is ChatMessage =>
        item &&
        typeof item.id === 'string' &&
        (item.role === 'user' || item.role === 'assistant') &&
        typeof item.content === 'string' &&
        typeof item.time === 'string',
    )
  } catch {
    return []
  }
}

export default function ChatAssistant() {
  const [messages, setMessages] = useState<ChatMessage[]>(loadHistory)
  const [input, setInput] = useState('')
  const [language, setLanguage] = useState<SupportedLanguage>(() => {
    const saved = localStorage.getItem('telecom-ai-preferred-language')
    return languages.some((item) => item.value === saved)
      ? (saved as SupportedLanguage)
      : 'auto'
  })

  useEffect(() => {
    const syncLanguage = () => {
      const saved = localStorage.getItem('telecom-ai-preferred-language')
      if (languages.some((item) => item.value === saved)) {
        setLanguage(saved as SupportedLanguage)
      }
    }

    window.addEventListener('telecom-preferences-updated', syncLanguage)
    return () => {
      window.removeEventListener('telecom-preferences-updated', syncLanguage)
    }
  }, [])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [requestId, setRequestId] = useState('')
  const [lastLanguage, setLastLanguage] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(messages))
    } catch {
      // Chat remains available for the current session if storage is unavailable.
    }
  }, [messages])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const sendMessage = async (text?: string) => {
    const message = (text ?? input).trim()
    if (!message || loading) return

    const userMessage: ChatMessage = {
      id: createId(),
      role: 'user',
      content: message,
      time: getTime(),
    }

    setMessages((current) => [...current, userMessage])
    setInput('')
    setError('')
    setRequestId('')
    setLoading(true)

    try {
      const result = await api.chat({
        message,
        preferred_language: language,
      })

      const assistantMessage: ChatMessage = {
        id: createId(),
        role: 'assistant',
        content: result.answer,
        time: getTime(),
        language: result.detected_language,
      }

      setMessages((current) => [...current, assistantMessage])
      setLastLanguage(result.detected_language || result.requested_language || '')
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message)
        setRequestId(err.requestId ?? '')
      } else {
        setError('Something went wrong. Please try again.')
      }
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  const clearConversation = () => {
    if (loading) return
    setMessages([])
    setError('')
    setRequestId('')
    setLastLanguage('')
    localStorage.removeItem(STORAGE_KEY)
  }

  return (
    <div className="grid min-h-[620px] gap-5 xl:grid-cols-[minmax(0,1fr)_280px]">
      <section className="flex min-h-[620px] min-w-0 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-5 py-4 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
              <Bot size={23} />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-900">Telecom AI Assistant</h3>
              <p className="mt-1 flex items-center gap-1.5 text-[11px] text-emerald-600">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                Ready to assist
              </p>
            </div>
          </div>

          <button
            onClick={clearConversation}
            disabled={loading || messages.length === 0}
            className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-[11px] font-medium text-slate-500 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
          >
            <Trash2 size={14} />
            Clear chat
          </button>
        </div>

        <div className="flex-1 space-y-5 overflow-y-auto bg-slate-50/70 px-4 py-6 sm:px-6">
          {messages.length === 0 ? (
            <div className="flex min-h-[390px] flex-col items-center justify-center text-center">
              <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-100 text-blue-600">
                <Sparkles size={30} />
              </div>
              <h3 className="text-xl font-bold text-slate-900">
                How can I help you today?
              </h3>
              <p className="mt-2 max-w-sm text-xs leading-6 text-slate-500">
                Ask me about mobile data, network coverage, SIM issues,
                telecom packages and other support topics.
              </p>
              <div className="mt-7 grid w-full max-w-lg gap-2 sm:grid-cols-2">
                {suggestions.map((suggestion) => (
                  <button
                    key={suggestion}
                    onClick={() => void sendMessage(suggestion)}
                    disabled={loading}
                    className="rounded-xl border border-slate-200 bg-white p-3 text-left text-[11px] leading-5 text-slate-600 transition hover:border-blue-300 hover:bg-blue-50 disabled:opacity-50"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-3 ${message.role === 'user' ? 'flex-row-reverse' : ''}`}
              >
                <div
                  className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${
                    message.role === 'user'
                      ? 'bg-slate-200 text-slate-600'
                      : 'bg-blue-100 text-blue-600'
                  }`}
                >
                  {message.role === 'user' ? <User size={16} /> : <Bot size={17} />}
                </div>

                <div className={`max-w-[85%] ${message.role === 'user' ? 'text-right' : ''}`}>
                  <div
                    className={`rounded-2xl px-4 py-3 text-left text-[13px] leading-6 shadow-sm ${
                      message.role === 'user'
                        ? 'rounded-tr-sm bg-blue-600 text-white'
                        : 'rounded-tl-sm border border-slate-200 bg-white text-slate-700'
                    }`}
                  >
                    <p className="whitespace-pre-wrap break-words">{message.content}</p>
                  </div>
                  <div className={`mt-1.5 flex items-center gap-2 text-[9px] text-slate-400 ${
                    message.role === 'user' ? 'justify-end' : ''
                  }`}>
                    <Clock size={10} />
                    {message.time}
                    {message.role === 'assistant' && message.language && (
                      <span>· {message.language}</span>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}

          {loading && (
            <div className="flex items-start gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-blue-100 text-blue-600">
                <Bot size={17} />
              </div>
              <div className="flex items-center gap-2 rounded-2xl rounded-tl-sm border border-slate-200 bg-white px-4 py-3 text-xs text-slate-500 shadow-sm">
                <LoaderCircle size={15} className="animate-spin text-blue-600" />
                AI is thinking...
              </div>
            </div>
          )}

          {error && (
            <div className="ml-11 rounded-xl border border-red-200 bg-red-50 p-3 text-left">
              <div className="flex items-center gap-2 text-xs font-semibold text-red-700">
                <CircleAlert size={15} />
                Unable to get a response
              </div>
              <p className="mt-1 text-[11px] leading-5 text-red-600">{error}</p>
              {requestId && (
                <p className="mt-1 text-[10px] text-red-500">
                  Request ID: {requestId}
                </p>
              )}
              <button
                onClick={() => void sendMessage(messages.filter((m) => m.role === 'user').at(-1)?.content)}
                disabled={loading || messages.filter((m) => m.role === 'user').length === 0}
                className="mt-2 text-[11px] font-semibold text-red-700 underline disabled:opacity-40"
              >
                Try again
              </button>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        <div className="border-t border-slate-100 bg-white p-4 sm:p-5">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <label className="flex items-center gap-2 text-[10px] font-medium text-slate-500">
              <Languages size={14} />
              Response language
            </label>
            <div className="relative">
              <select
                value={language}
                onChange={(event) => setLanguage(event.target.value as SupportedLanguage)}
                className="appearance-none rounded-lg border border-slate-200 bg-slate-50 py-2 pl-3 pr-8 text-[11px] font-medium text-slate-700 outline-none focus:border-blue-400"
              >
                {languages.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
              <ChevronDown size={13} className="pointer-events-none absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
            </div>
          </div>

          <form
            onSubmit={(event) => {
              event.preventDefault()
              void sendMessage()
            }}
            className="flex items-end gap-2 rounded-xl border border-slate-200 bg-slate-50 p-2 transition focus-within:border-blue-300 focus-within:ring-2 focus-within:ring-blue-100"
          >
            <textarea
              ref={inputRef}
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === 'Enter' && !event.shiftKey) {
                  event.preventDefault()
                  void sendMessage()
                }
              }}
              placeholder="Type your telecom question..."
              rows={2}
              maxLength={5000}
              disabled={loading}
              className="max-h-32 min-h-12 flex-1 resize-y bg-transparent px-2 py-2 text-xs leading-5 text-slate-800 outline-none placeholder:text-slate-400 disabled:opacity-60"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-blue-600 text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300"
              aria-label="Send message"
            >
              {loading ? <LoaderCircle size={17} className="animate-spin" /> : <Send size={17} />}
            </button>
          </form>
          <div className="mt-2 flex items-center justify-between text-[9px] text-slate-400">
            <span>Enter to send · Shift + Enter for new line</span>
            <span>{input.length}/5000</span>
          </div>
        </div>
      </section>

      <aside className="space-y-4">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
              <Sparkles size={16} />
            </div>
            <h3 className="text-xs font-bold text-slate-800">Assistant capabilities</h3>
          </div>
          <div className="space-y-3">
            {[
              'Multilingual telecom support',
              'Knowledge-base retrieval (RAG)',
              'Structured AI tool calling',
              'Network and SIM troubleshooting',
            ].map((item) => (
              <div key={item} className="flex items-start gap-2 text-[11px] leading-5 text-slate-600">
                <Check size={14} className="mt-0.5 shrink-0 text-emerald-500" />
                {item}
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-slate-700">
            <MessageSquare size={15} />
            <h3 className="text-xs font-bold">Conversation details</h3>
          </div>
          <div className="space-y-3 text-[11px]">
            <div className="flex justify-between gap-2">
              <span className="text-slate-500">Messages</span>
              <span className="font-semibold text-slate-800">{messages.length}</span>
            </div>
            <div className="flex justify-between gap-2">
              <span className="text-slate-500">Selected language</span>
              <span className="font-semibold text-slate-800">
                {languages.find((item) => item.value === language)?.label}
              </span>
            </div>
            {lastLanguage && (
              <div className="flex justify-between gap-2">
                <span className="text-slate-500">Last detected</span>
                <span className="font-semibold text-slate-800">{lastLanguage}</span>
              </div>
            )}
            <div className="flex justify-between gap-2">
              <span className="text-slate-500">History storage</span>
              <span className="font-semibold text-emerald-600">This browser</span>
            </div>
          </div>
        </section>

        <div className="rounded-xl border border-blue-100 bg-blue-50 p-4">
          <div className="flex items-center gap-2 text-[11px] font-semibold text-blue-800">
            <Wifi size={14} />
            Helpful tip
          </div>
          <p className="mt-2 text-[10px] leading-5 text-blue-700">
            Describe your telecom issue clearly. Include the service type and
            what you have already tried for more useful guidance.
          </p>
        </div>
      </aside>
    </div>
  )
}



