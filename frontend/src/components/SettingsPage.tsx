import { useEffect, useState } from 'react'
import { Bell, Check, Globe, Moon, RotateCcw, Sun } from 'lucide-react'
import type { SupportedLanguage } from '@/types/api'

const LANGUAGE_KEY = 'telecom-ai-preferred-language'
const THEME_KEY = 'telecom-ai-theme'
const NOTIFICATION_KEY = 'telecom-ai-notifications'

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

function readLanguage(): SupportedLanguage {
  const saved = localStorage.getItem(LANGUAGE_KEY)
  return languages.some((item) => item.value === saved) ? saved as SupportedLanguage : 'auto'
}

export default function SettingsPage() {
  const [language, setLanguage] = useState<SupportedLanguage>(readLanguage)
  const [theme, setTheme] = useState(() => localStorage.getItem(THEME_KEY) === 'dark' ? 'dark' : 'light')
  const [notifications, setNotifications] = useState(() => localStorage.getItem(NOTIFICATION_KEY) !== 'false')
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
    localStorage.setItem(THEME_KEY, theme)
  }, [theme])

  const savePreferences = () => {
    localStorage.setItem(LANGUAGE_KEY, language)
    localStorage.setItem(NOTIFICATION_KEY, String(notifications))
    setSaved(true)
    window.setTimeout(() => setSaved(false), 2500)
    window.dispatchEvent(new Event('telecom-preferences-updated'))
  }

  const resetPreferences = () => {
    setLanguage('auto')
    setTheme('light')
    setNotifications(true)
    localStorage.setItem(LANGUAGE_KEY, 'auto')
    localStorage.setItem(THEME_KEY, 'light')
    localStorage.setItem(NOTIFICATION_KEY, 'true')
    setSaved(false)
    window.dispatchEvent(new Event('telecom-preferences-updated'))
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="rounded-2xl border border-blue-100 bg-blue-50 p-5">
        <p className="text-sm font-bold text-blue-900">Workspace preferences</p>
        <p className="mt-1 text-xs leading-5 text-blue-700">These preferences are saved locally in this browser. They are not account-level server settings.</p>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-50 text-blue-600"><Globe size={19} /></div>
          <div><h3 className="text-sm font-bold text-slate-900">Language preference</h3><p className="mt-1 text-[11px] text-slate-500">Default response language for AI conversations</p></div>
        </div>
        <div className="pt-5">
          <label className="mb-2 block text-xs font-semibold text-slate-700">Preferred language</label>
          <select value={language} onChange={(e) => setLanguage(e.target.value as SupportedLanguage)} className="w-full max-w-md rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 outline-none focus:border-blue-400">
            {languages.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
          </select>
          <p className="mt-2 text-[10px] text-slate-400">The AI Assistant will use this preference when you open it.</p>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-50 text-violet-600"><Sun size={19} /></div>
          <div><h3 className="text-sm font-bold text-slate-900">Appearance</h3><p className="mt-1 text-[11px] text-slate-500">Choose your workspace theme</p></div>
        </div>
        <div className="grid gap-3 pt-5 sm:grid-cols-2">
          <button onClick={() => setTheme('light')} className={`flex items-center gap-3 rounded-xl border p-4 text-left ${theme === 'light' ? 'border-blue-500 bg-blue-50' : 'border-slate-200'}`}>
            <Sun size={20} className="text-amber-500" /><div><p className="text-xs font-bold text-slate-800">Light mode</p><p className="mt-1 text-[10px] text-slate-500">Bright workspace</p></div>{theme === 'light' && <Check size={16} className="ml-auto text-blue-600" />}
          </button>
          <button onClick={() => setTheme('dark')} className={`flex items-center gap-3 rounded-xl border p-4 text-left ${theme === 'dark' ? 'border-blue-500 bg-blue-50' : 'border-slate-200'}`}>
            <Moon size={20} className="text-indigo-500" /><div><p className="text-xs font-bold text-slate-800">Dark mode</p><p className="mt-1 text-[10px] text-slate-500">Low-light workspace</p></div>{theme === 'dark' && <Check size={16} className="ml-auto text-blue-600" />}
          </button>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-50 text-emerald-600"><Bell size={19} /></div>
          <div className="flex-1"><h3 className="text-sm font-bold text-slate-900">Notifications preference</h3><p className="mt-1 text-[11px] text-slate-500">Save your local notification preference</p></div>
          <button role="switch" aria-checked={notifications} onClick={() => setNotifications((value) => !value)} className={`relative h-6 w-11 rounded-full transition ${notifications ? 'bg-blue-600' : 'bg-slate-300'}`}><span className={`absolute top-1 h-4 w-4 rounded-full bg-white transition-all ${notifications ? 'left-6' : 'left-1'}`} /></button>
        </div>
        <p className="mt-3 text-[10px] text-slate-400">This is a stored preference only; push/email notification delivery is not connected.</p>
      </section>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <button onClick={resetPreferences} className="flex items-center gap-2 rounded-xl border border-slate-200 px-4 py-3 text-xs font-semibold text-slate-600 hover:bg-slate-50"><RotateCcw size={14} /> Reset preferences</button>
        <button onClick={savePreferences} className="flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-xs font-semibold text-white hover:bg-blue-700"><Check size={15} /> {saved ? 'Saved' : 'Save preferences'}</button>
      </div>
    </div>
  )
}
