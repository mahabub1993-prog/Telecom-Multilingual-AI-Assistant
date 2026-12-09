import { useState } from 'react'
import { AlertCircle, CheckCircle2, Clock, FileText, LoaderCircle, ShieldCheck } from 'lucide-react'
import { api, ApiError } from '@/services/api'

const categories = [
  { value: 'network', label: 'Network issue' },
  { value: 'internet', label: 'Internet / Data issue' },
  { value: 'billing', label: 'Billing issue' },
  { value: 'payment', label: 'Payment issue' },
  { value: 'sim', label: 'SIM card issue' },
  { value: 'other', label: 'Other' },
]

type ComplaintForm = {
  phone_number: string
  category: string
  description: string
}

export default function ComplaintsPage() {
  const [form, setForm] = useState<ComplaintForm>({
    phone_number: '',
    category: 'network',
    description: '',
  })
  const [token, setToken] = useState('')
  const [expiresIn, setExpiresIn] = useState(5)
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState('')
  const [error, setError] = useState('')

  const update = (field: keyof ComplaintForm, value: string) => {
    setForm((current) => ({ ...current, [field]: value }))
    setToken('')
    setSuccess('')
    setError('')
  }

  const requestConfirmation = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const result = await api.confirmComplaint(form)
      setToken(result.confirmation_token)
      setExpiresIn(result.expires_in_minutes)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to request confirmation.')
    } finally {
      setLoading(false)
    }
  }

  const submitComplaint = async () => {
    if (!token) return
    setLoading(true)
    setError('')

    try {
      const result = await api.submitComplaint({
        ...form,
        confirmation_token: token,
      })
      setSuccess(result.message || 'Your complaint was submitted successfully.')
      setToken('')
      setForm({ phone_number: '', category: 'network', description: '' })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to submit complaint.')
      setToken('')
    } finally {
      setLoading(false)
    }
  }

  const inputClass = 'w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-blue-400 focus:ring-2 focus:ring-blue-100'

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-3">
        {[
          { label: 'Secure submission', detail: 'Token-protected confirmation', icon: ShieldCheck },
          { label: 'Quick process', detail: 'Two-step submission', icon: Clock },
          { label: 'Support categories', detail: 'Six complaint categories', icon: FileText },
        ].map((item) => (
          <div key={item.label} className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
              <item.icon size={19} />
            </div>
            <div>
              <p className="text-xs font-bold text-slate-800">{item.label}</p>
              <p className="mt-1 text-[10px] text-slate-500">{item.detail}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
          <div className="mb-6">
            <h3 className="text-base font-bold text-slate-900">Submit a support complaint</h3>
            <p className="mt-1 text-xs leading-5 text-slate-500">Provide your mobile number and describe the issue. You will review the details before final submission.</p>
          </div>

          <form onSubmit={requestConfirmation} className="space-y-5">
            <div>
              <label className="mb-2 block text-xs font-semibold text-slate-700">Mobile number</label>
              <input
                required
                value={form.phone_number}
                onChange={(e) => update('phone_number', e.target.value)}
                placeholder="01XXXXXXXXX or +8801XXXXXXXXX"
                className={inputClass}
                maxLength={16}
              />
              <p className="mt-1.5 text-[10px] text-slate-400">Bangladesh mobile number (013–019)</p>
            </div>

            <div>
              <label className="mb-2 block text-xs font-semibold text-slate-700">Complaint category</label>
              <select value={form.category} onChange={(e) => update('category', e.target.value)} className={inputClass}>
                {categories.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
              </select>
            </div>

            <div>
              <div className="mb-2 flex justify-between">
                <label className="text-xs font-semibold text-slate-700">Describe your issue</label>
                <span className="text-[10px] text-slate-400">{form.description.length}/1000</span>
              </div>
              <textarea
                required
                value={form.description}
                onChange={(e) => update('description', e.target.value)}
                maxLength={1000}
                rows={5}
                placeholder="Explain what happened and when the issue started..."
                className={`${inputClass} resize-y`}
              />
            </div>

            {error && (
              <div role="alert" className="flex gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-xs text-red-700">
                <AlertCircle size={16} className="shrink-0" /> {error}
              </div>
            )}

            {success && (
              <div role="status" className="flex gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-700">
                <CheckCircle2 size={16} className="shrink-0" /> {success}
              </div>
            )}

            {!token ? (
              <button type="submit" disabled={loading || !form.phone_number.trim() || !form.description.trim()} className="flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3.5 text-xs font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300">
                {loading ? <LoaderCircle size={16} className="animate-spin" /> : <ShieldCheck size={16} />}
                Request confirmation
              </button>
            ) : (
              <div className="space-y-4 rounded-xl border border-blue-200 bg-blue-50 p-4">
                <div className="flex items-center gap-2 text-sm font-bold text-blue-900">
                  <ShieldCheck size={18} /> Review and confirm
                </div>
                <p className="text-xs leading-5 text-blue-800">Your confirmation token is ready and expires in approximately {expiresIn} minutes. Review your details before submitting.</p>
                <div className="space-y-2 rounded-lg bg-white p-3 text-xs text-slate-700">
                  <p><strong>Phone:</strong> {form.phone_number}</p>
                  <p><strong>Category:</strong> {categories.find((c) => c.value === form.category)?.label}</p>
                  <p className="break-words"><strong>Description:</strong> {form.description}</p>
                </div>
                <button type="button" onClick={() => void submitComplaint()} disabled={loading} className="flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-600 px-4 py-3 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50">
                  {loading ? <LoaderCircle size={16} className="animate-spin" /> : <CheckCircle2 size={16} />}
                  Confirm & Submit Complaint
                </button>
                <button type="button" onClick={() => setToken('')} disabled={loading} className="w-full text-xs font-medium text-slate-500 hover:text-slate-800">Cancel confirmation</button>
              </div>
            )}
          </form>
        </section>

        <aside className="space-y-4">
          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-sm font-bold text-slate-800">How it works</h3>
            <div className="mt-5 space-y-5">
              {[
                ['01', 'Provide details', 'Enter your mobile number and complaint information.'],
                ['02', 'Request confirmation', 'The server generates a short-lived confirmation token.'],
                ['03', 'Submit securely', 'Review and confirm to create your complaint.'],
              ].map(([number, title, detail]) => (
                <div key={number} className="flex gap-3">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-xs font-bold text-blue-600">{number}</span>
                  <div><p className="text-xs font-semibold text-slate-800">{title}</p><p className="mt-1 text-[10px] leading-5 text-slate-500">{detail}</p></div>
                </div>
              ))}
            </div>
          </section>
          <div className="rounded-xl border border-amber-200 bg-amber-50 p-4">
            <p className="text-xs font-bold text-amber-900">Important</p>
            <p className="mt-2 text-[11px] leading-5 text-amber-800">Your confirmation token is single-use and expires after five minutes. This demo does not provide a complaint tracking/history endpoint.</p>
          </div>
        </aside>
      </div>
    </div>
  )
}
