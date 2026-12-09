import { useEffect, useState } from 'react'
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  Bot,
  ChevronDown,
  CircleHelp,
  FileText,
  Headphones,
  LayoutDashboard,
  Menu,
  MessageSquare,
  MoreHorizontal,
  Network,
  Package,
  Plus,
  Search,
  Settings,
  ShieldCheck,
  Smartphone,
  Sparkles,
  Wifi,
  X,
  Zap,
} from 'lucide-react'
import { api, ApiError } from '@/services/api'
import ChatAssistant from '@/components/ChatAssistant'
import ComplaintsPage from '@/components/ComplaintsPage'
import PackagesPage from '@/components/PackagesPage'
import SettingsPage from '@/components/SettingsPage'

type Page =
  | 'Overview'
  | 'AI Assistant'
  | 'Complaints'
  | 'Packages'
  | 'Settings'

const navigation = [
  { label: 'Overview' as Page, icon: LayoutDashboard },
  { label: 'AI Assistant' as Page, icon: Bot },
  { label: 'Complaints' as Page, icon: FileText },
  { label: 'Packages' as Page, icon: Package },
]

const activities = [
  {
    icon: Wifi,
    title: 'Internet package activated',
    detail: 'Weekly 5 GB package',
    time: 'Today, 10:42 AM',
    status: 'Completed',
  },
  {
    icon: MessageSquare,
    title: 'AI support conversation',
    detail: 'Mobile data connectivity',
    time: 'Today, 09:18 AM',
    status: 'Completed',
  },
  {
    icon: FileText,
    title: 'Support request reviewed',
    detail: 'Network coverage inquiry',
    time: 'Yesterday',
    status: 'Reviewed',
  },
]

const usage = [
  { day: 'Mon', value: 42 },
  { day: 'Tue', value: 68 },
  { day: 'Wed', value: 52 },
  { day: 'Thu', value: 84 },
  { day: 'Fri', value: 61 },
  { day: 'Sat', value: 92 },
  { day: 'Sun', value: 72 },
]

function App() {
  const [activePage, setActivePage] = useState<Page>('Overview')
  const [backendOnline, setBackendOnline] = useState<boolean | null>(null)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [currentTime, setCurrentTime] = useState('')

  useEffect(() => {
    let active = true

    const checkBackend = async () => {
      try {
        await api.health()
        if (active) setBackendOnline(true)
      } catch (error) {
        if (active) {
          setBackendOnline(false)
          if (error instanceof ApiError) {
            console.warn('Backend health check:', error.message)
          }
        }
      }
    }

    void checkBackend()

    const updateTime = () => {
      setCurrentTime(
        new Intl.DateTimeFormat('en-US', {
          weekday: 'long',
          month: 'long',
          day: 'numeric',
        }).format(new Date()),
      )
    }

    updateTime()

    return () => {
      active = false
    }
  }, [])

  const navigate = (page: Page) => {
    setActivePage(page)
    setMobileMenuOpen(false)
  }

  const pageDescriptions: Record<Page, string> = {
    Overview: 'Monitor your telecom support workspace.',
    'AI Assistant': 'Your multilingual AI customer support workspace.',
    Complaints: 'Manage and submit customer support requests.',
    Packages: 'Explore available telecom packages.',
    Settings: 'Manage your application preferences.',
  }

  return (
    <div className="min-h-screen bg-[#f7f8fc] text-slate-900">
      {mobileMenuOpen && (
        <button
          aria-label="Close navigation"
          className="fixed inset-0 z-40 bg-slate-950/40 lg:hidden"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-[264px] flex-col bg-[#111827] text-white transition-transform duration-300 lg:translate-x-0 ${
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-[82px] items-center justify-between border-b border-white/10 px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-500 shadow-lg shadow-blue-500/20">
              <Network size={22} />
            </div>
            <div>
              <h1 className="text-[15px] font-bold tracking-tight">
                Telecom<span className="text-blue-400">AI</span>
              </h1>
              <p className="text-[10px] tracking-[2px] text-slate-400">
                SUPPORT PLATFORM
              </p>
            </div>
          </div>
          <button
            className="rounded-lg p-2 text-slate-400 hover:bg-white/10 lg:hidden"
            onClick={() => setMobileMenuOpen(false)}
            aria-label="Close menu"
          >
            <X size={19} />
          </button>
        </div>

        <div className="px-4 pt-7">
          <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[1.8px] text-slate-500">
            Workspace
          </p>
          <nav className="space-y-1">
            {navigation.map((item) => {
              const Icon = item.icon
              const selected = activePage === item.label

              return (
                <button
                  key={item.label}
                  onClick={() => navigate(item.label)}
                  className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-[13px] font-medium transition ${
                    selected
                      ? 'bg-blue-500 text-white shadow-lg shadow-blue-950/30'
                      : 'text-slate-400 hover:bg-white/5 hover:text-white'
                  }`}
                >
                  <Icon size={18} />
                  <span>{item.label}</span>
                  {item.label === 'Complaints' && (
                    <span className="ml-auto rounded-md bg-white/10 px-2 py-0.5 text-[10px]">
                      New
                    </span>
                  )}
                </button>
              )
            })}
          </nav>
        </div>

        <div className="mt-9 px-4">
          <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[1.8px] text-slate-500">
            Preferences
          </p>
          <button
            onClick={() => navigate('Settings')}
            className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-[13px] font-medium transition ${
              activePage === 'Settings'
                ? 'bg-blue-500 text-white'
                : 'text-slate-400 hover:bg-white/5 hover:text-white'
            }`}
          >
            <Settings size={18} />
            Settings
          </button>
          <button
            onClick={() => navigate('AI Assistant')}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-[13px] font-medium text-slate-400 transition hover:bg-white/5 hover:text-white"
          >
            <CircleHelp size={18} />
            Help & Support
          </button>
        </div>

        <div className="mt-auto p-4">
          <div className="rounded-2xl border border-white/10 bg-white/[0.04] p-4">
            <div className="mb-3 flex items-center gap-2">
              <Sparkles size={16} className="text-blue-400" />
              <span className="text-xs font-semibold">AI Support Assistant</span>
            </div>
            <p className="mb-4 text-[11px] leading-5 text-slate-400">
              Get multilingual assistance for telecom support tasks.
            </p>
            <button
              onClick={() => navigate('AI Assistant')}
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-500 px-3 py-2.5 text-xs font-semibold transition hover:bg-blue-400"
            >
              Open Assistant <ArrowRight size={14} />
            </button>
          </div>

          <div className="mt-5 flex items-center gap-3 border-t border-white/10 px-2 pt-4">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-blue-400 to-indigo-500 text-xs font-bold">
              MA
            </div>
            <div className="min-w-0 flex-1">
              <p className="truncate text-xs font-semibold">Workspace Admin</p>
              <p className="text-[10px] text-slate-500">Administrator</p>
            </div>
            <MoreHorizontal size={18} className="text-slate-500" />
          </div>
        </div>
      </aside>

      <main className="min-h-screen lg:ml-[264px]">
        <header className="sticky top-0 z-30 flex h-[76px] items-center justify-between border-b border-slate-200/80 bg-white/90 px-5 backdrop-blur-xl sm:px-8">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileMenuOpen(true)}
              aria-label="Open navigation"
              className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
            >
              <Menu size={21} />
            </button>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-[16px] font-bold tracking-tight">
                  {activePage}
                </h2>
                <span className="hidden rounded-md bg-slate-100 px-2 py-1 text-[9px] font-medium text-slate-500 sm:inline">
                  WORKSPACE
                </span>
              </div>
              <p className="mt-0.5 hidden text-[11px] text-slate-500 sm:block">
                {pageDescriptions[activePage]}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 sm:gap-5">
            <div className="hidden items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 md:flex">
              <Search size={14} className="text-slate-400" />
              <span className="text-[11px] text-slate-400">
                Search workspace
              </span>
              <kbd className="ml-5 rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[9px] text-slate-400">
                /
              </kbd>
            </div>
            <div
              className={`flex items-center gap-2 rounded-full px-3 py-2 text-[10px] font-semibold ${
                backendOnline === true
                  ? 'bg-emerald-50 text-emerald-700'
                  : backendOnline === false
                    ? 'bg-red-50 text-red-700'
                    : 'bg-amber-50 text-amber-700'
              }`}
            >
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  backendOnline === true
                    ? 'bg-emerald-500'
                    : backendOnline === false
                      ? 'bg-red-500'
                      : 'bg-amber-500'
                }`}
              />
              <span className="hidden sm:inline">
                {backendOnline === true
                  ? 'Backend Online'
                  : backendOnline === false
                    ? 'Backend Offline'
                    : 'Connecting'}
              </span>
            </div>
            <button
              onClick={() => navigate('Settings')}
              aria-label="Settings"
              className="hidden rounded-lg p-2 text-slate-500 hover:bg-slate-100 sm:block"
            >
              <Settings size={18} />
            </button>
            <button className="flex items-center gap-2 rounded-full border border-slate-200 p-1 pr-2.5 hover:bg-slate-50">
              <div className="flex h-7 w-7 items-center justify-center rounded-full bg-blue-100 text-[10px] font-bold text-blue-700">
                MA
              </div>
              <ChevronDown size={13} className="text-slate-500" />
            </button>
          </div>
        </header>

        <div className="mx-auto max-w-[1440px] px-5 py-7 sm:px-8 sm:py-9">
          {activePage === 'Overview' ? (
            <>
              <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
                <div>
                  <p className="mb-2 text-xs font-medium text-slate-500">
                    {currentTime}
                  </p>
                  <h2 className="text-[25px] font-bold tracking-tight text-slate-900 sm:text-[30px]">
                    Welcome to your workspace <span>👋</span>
                  </h2>
                  <p className="mt-2 text-[13px] text-slate-500">
                    Here is an overview of your telecom AI support platform.
                  </p>
                </div>
                <button
                  onClick={() => navigate('AI Assistant')}
                  className="flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-xs font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-700"
                >
                  <Plus size={16} /> Start new conversation
                </button>
              </div>

              <div className="mb-7 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  {
                    title: 'AI Conversations',
                    value: '128',
                    change: '+12.8%',
                    icon: MessageSquare,
                    color: 'blue',
                  },
                  {
                    title: 'Support Requests',
                    value: '24',
                    change: '+4.2%',
                    icon: Headphones,
                    color: 'violet',
                  },
                  {
                    title: 'Available Packages',
                    value: '08',
                    change: 'Demo data',
                    icon: Package,
                    color: 'amber',
                  },
                  {
                    title: 'System Availability',
                    value: backendOnline === true ? 'Online' : backendOnline === false ? 'Offline' : 'Checking',
                    change: 'Live health check',
                    icon: ShieldCheck,
                    color: 'emerald',
                  },
                ].map((card) => {
                  const Icon = card.icon
                  const colors: Record<string, string> = {
                    blue: 'bg-blue-50 text-blue-600',
                    violet: 'bg-violet-50 text-violet-600',
                    amber: 'bg-amber-50 text-amber-600',
                    emerald: 'bg-emerald-50 text-emerald-600',
                  }

                  return (
                    <div
                      key={card.title}
                      className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm shadow-slate-200/40"
                    >
                      <div className="mb-5 flex items-center justify-between">
                        <span className="text-[11px] font-medium text-slate-500">
                          {card.title}
                        </span>
                        <div className={`flex h-9 w-9 items-center justify-center rounded-xl ${colors[card.color]}`}>
                          <Icon size={18} />
                        </div>
                      </div>
                      <div className="flex items-end justify-between gap-2">
                        <h3 className="text-[27px] font-bold tracking-tight">
                          {card.value}
                        </h3>
                        <span className="mb-1 text-[10px] text-slate-400">
                          {card.change}
                        </span>
                      </div>
                    </div>
                  )
                })}
              </div>

              <div className="mb-7 grid grid-cols-1 gap-5 xl:grid-cols-[1.65fr_1fr]">
                <section className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm shadow-slate-200/40 sm:p-6">
                  <div className="mb-7 flex items-center justify-between">
                    <div>
                      <h3 className="text-sm font-bold">Platform activity</h3>
                      <p className="mt-1 text-[11px] text-slate-500">
                        Weekly activity overview · Demo data
                      </p>
                    </div>
                    <button className="rounded-lg border border-slate-200 px-3 py-2 text-[10px] font-medium text-slate-600">
                      This week <ChevronDown size={12} className="ml-2 inline" />
                    </button>
                  </div>
                  <div className="mb-3 flex items-end gap-5">
                    <span className="text-[30px] font-bold tracking-tight">1,284</span>
                    <span className="mb-1 flex items-center gap-1 text-[10px] font-semibold text-emerald-600">
                      <ArrowUpRight size={13} /> 8.4%
                    </span>
                    <span className="mb-1 text-[10px] text-slate-400">
                      compared to last week
                    </span>
                  </div>
                  <div className="flex h-[174px] items-end justify-between gap-3 border-b border-slate-100 pb-2">
                    {usage.map((item) => (
                      <div key={item.day} className="flex h-full flex-1 flex-col items-center justify-end gap-2">
                        <div className="flex h-full w-full items-end justify-center">
                          <div
                            className={`w-full max-w-[38px] rounded-t-md transition-all ${
                              item.day === 'Sat'
                                ? 'bg-blue-600'
                                : 'bg-blue-100 hover:bg-blue-300'
                            }`}
                            style={{ height: `${item.value}%` }}
                          />
                        </div>
                        <span className="text-[10px] text-slate-400">{item.day}</span>
                      </div>
                    ))}
                  </div>
                  <div className="mt-4 flex flex-wrap items-center gap-5 text-[10px] text-slate-500">
                    <span className="flex items-center gap-2">
                      <span className="h-2 w-2 rounded-sm bg-blue-600" />
                      Current activity
                    </span>
                    <span className="flex items-center gap-2">
                      <span className="h-2 w-2 rounded-sm bg-blue-100" />
                      Daily volume
                    </span>
                  </div>
                </section>

                <section className="overflow-hidden rounded-2xl bg-gradient-to-br from-[#1d4ed8] via-[#1e40af] to-[#312e81] p-6 text-white shadow-lg shadow-blue-900/10">
                  <div className="mb-8 flex items-center justify-between">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/20 bg-white/10">
                      <Bot size={21} />
                    </div>
                    <span className="rounded-full border border-white/20 bg-white/10 px-3 py-1 text-[9px] font-semibold tracking-wide">
                      AI POWERED
                    </span>
                  </div>
                  <h3 className="text-[22px] font-bold leading-tight">
                    Your multilingual
                    <br />
                    support assistant
                  </h3>
                  <p className="mt-3 max-w-[260px] text-[11px] leading-6 text-blue-100">
                    Assist customers with telecom questions through intelligent, language-aware conversations.
                  </p>
                  <div className="my-6 flex flex-wrap gap-2">
                    {['বাংলা', 'English', 'हिन्दी', 'العربية'].map((language) => (
                      <span key={language} className="rounded-lg border border-white/20 bg-white/10 px-2.5 py-1.5 text-[10px]">
                        {language}
                      </span>
                    ))}
                  </div>
                  <button
                    onClick={() => navigate('AI Assistant')}
                    className="flex w-full items-center justify-between rounded-xl bg-white px-4 py-3 text-xs font-bold text-blue-700 transition hover:bg-blue-50"
                  >
                    Launch AI Assistant <ArrowRight size={16} />
                  </button>
                </section>
              </div>

              <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1.65fr_1fr]">
                <section className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm shadow-slate-200/40 sm:p-6">
                  <div className="mb-5 flex items-center justify-between">
                    <div>
                      <h3 className="text-sm font-bold">Recent activity</h3>
                      <p className="mt-1 text-[11px] text-slate-500">
                        Latest workspace events · Demo data
                      </p>
                    </div>
                    <button className="text-[11px] font-semibold text-blue-600 hover:text-blue-700">
                      View all
                    </button>
                  </div>
                  <div className="divide-y divide-slate-100">
                    {activities.map((activity) => {
                      const Icon = activity.icon
                      return (
                        <div key={activity.title} className="flex items-center gap-3 py-4 first:pt-1 last:pb-1">
                          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-slate-50 text-slate-500">
                            <Icon size={17} />
                          </div>
                          <div className="min-w-0 flex-1">
                            <p className="truncate text-xs font-semibold">{activity.title}</p>
                            <p className="mt-1 truncate text-[10px] text-slate-500">{activity.detail}</p>
                          </div>
                          <div className="hidden text-right sm:block">
                            <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-[9px] font-semibold text-emerald-700">
                              {activity.status}
                            </span>
                            <p className="mt-2 text-[9px] text-slate-400">{activity.time}</p>
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </section>

                <section className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm shadow-slate-200/40 sm:p-6">
                  <div className="mb-5">
                    <h3 className="text-sm font-bold">Quick actions</h3>
                    <p className="mt-1 text-[11px] text-slate-500">
                      Common support operations
                    </p>
                  </div>
                  <div className="space-y-3">
                    {[
                      {
                        label: 'Start AI conversation',
                        detail: 'Ask telecom questions',
                        icon: Bot,
                        page: 'AI Assistant' as Page,
                      },
                      {
                        label: 'Submit a complaint',
                        detail: 'Create a support request',
                        icon: FileText,
                        page: 'Complaints' as Page,
                      },
                      {
                        label: 'Browse packages',
                        detail: 'Explore available plans',
                        icon: Smartphone,
                        page: 'Packages' as Page,
                      },
                    ].map((action) => {
                      const Icon = action.icon
                      return (
                        <button
                          key={action.label}
                          onClick={() => navigate(action.page)}
                          className="group flex w-full items-center gap-3 rounded-xl border border-slate-100 p-3 text-left transition hover:border-blue-200 hover:bg-blue-50/50"
                        >
                          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
                            <Icon size={18} />
                          </div>
                          <div className="min-w-0 flex-1">
                            <p className="text-[11px] font-semibold">{action.label}</p>
                            <p className="mt-1 text-[10px] text-slate-500">{action.detail}</p>
                          </div>
                          <ArrowRight size={15} className="text-slate-300 transition group-hover:translate-x-1 group-hover:text-blue-600" />
                        </button>
                      )
                    })}
                  </div>
                  <div className="mt-5 rounded-xl bg-slate-50 p-3">
                    <div className="flex items-center gap-2 text-[10px] font-semibold text-slate-600">
                      <Zap size={14} className="text-amber-500" />
                      Built for intelligent support
                    </div>
                    <p className="mt-1 text-[10px] leading-5 text-slate-500">
                      AI-powered workflows with structured tool calling and knowledge retrieval.
                    </p>
                  </div>
                </section>
              </div>
            </>
          ) : activePage === 'AI Assistant' ? (
            <ChatAssistant />
          ) : activePage === 'Complaints' ? (
            <ComplaintsPage />
          ) : activePage === 'Packages' ? (
            <PackagesPage />
          ) : (
            <SettingsPage />
          )}

          <footer className="mt-8 flex flex-col justify-between gap-2 border-t border-slate-200/80 pt-5 text-[10px] text-slate-400 sm:flex-row sm:items-center">
            <p>© 2026 Telecom AI Assistant. All rights reserved.</p>
            <div className="flex items-center gap-4">
              <span className="flex items-center gap-1.5">
                <Activity size={12} /> AI-powered support platform
              </span>
              <span>Version 1.0.0</span>
            </div>
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App





