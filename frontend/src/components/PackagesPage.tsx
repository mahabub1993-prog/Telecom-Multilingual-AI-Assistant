import { useMemo, useState } from 'react'
import { Check, Clock, Database, Wifi } from 'lucide-react'

const catalog = [
  { id: 'PKG001', name: 'Daily Internet Pack', data: 1, days: 1, price: 20, category: 'daily' },
  { id: 'PKG002', name: 'Weekly Internet Pack', data: 5, days: 7, price: 99, category: 'weekly' },
  { id: 'PKG003', name: 'Monthly Internet Pack', data: 20, days: 30, price: 299, category: 'monthly' },
  { id: 'PKG004', name: 'Monthly Heavy User Pack', data: 50, days: 30, price: 599, category: 'monthly' },
]

const filters = ['all', 'daily', 'weekly', 'monthly'] as const

export default function PackagesPage() {
  const [filter, setFilter] = useState<(typeof filters)[number]>('all')
  const [maxPrice, setMaxPrice] = useState('')

  const packages = useMemo(() => catalog.filter((item) =>
    (filter === 'all' || item.category === filter) &&
    (!maxPrice || item.price <= Number(maxPrice)),
  ), [filter, maxPrice])

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4">
        <div className="flex items-start gap-3">
          <Database size={19} className="mt-0.5 shrink-0 text-amber-700" />
          <div>
            <p className="text-xs font-bold text-amber-900">Demo package catalogue — not live operator offers</p>
            <p className="mt-1 text-[11px] leading-5 text-amber-800">These fictional packages match the backend demonstration catalogue. No purchase or activation is available in this version.</p>
          </div>
        </div>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h3 className="text-sm font-bold text-slate-900">Internet packages</h3>
            <p className="mt-1 text-[11px] text-slate-500">Browse demo plans by validity and price</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {filters.map((item) => (
              <button key={item} onClick={() => setFilter(item)} className={`rounded-lg px-3 py-2 text-[11px] font-semibold capitalize transition ${filter === item ? 'bg-blue-600 text-white' : 'border border-slate-200 text-slate-600 hover:bg-slate-50'}`}>
                {item}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
          <p className="text-xs text-slate-500">{packages.length} packages found</p>
          <label className="flex items-center gap-2 text-[11px] text-slate-500">
            Maximum price (BDT)
            <input type="number" min="0" value={maxPrice} onChange={(e) => setMaxPrice(e.target.value)} placeholder="Any" className="w-24 rounded-lg border border-slate-200 px-3 py-2 text-xs text-slate-800 outline-none focus:border-blue-400" />
          </label>
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-2">
          {packages.map((item, index) => (
            <article key={item.id} className="relative overflow-hidden rounded-2xl border border-slate-200 p-5 transition hover:-translate-y-0.5 hover:border-blue-200 hover:shadow-md">
              {index === 0 && filter === 'all' && (
                <span className="absolute right-4 top-4 rounded-full bg-blue-50 px-2.5 py-1 text-[9px] font-bold text-blue-700">STARTER</span>
              )}
              <div className="flex items-center gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600"><Wifi size={21} /></div>
                <div><p className="text-sm font-bold text-slate-900">{item.name}</p><p className="mt-1 text-[10px] text-slate-400">{item.id}</p></div>
              </div>
              <div className="my-6 flex items-end gap-2">
                <span className="text-4xl font-bold tracking-tight text-slate-900">{item.data}</span>
                <span className="mb-1 text-sm font-semibold text-slate-500">GB data</span>
              </div>
              <div className="flex items-center justify-between border-t border-slate-100 pt-4">
                <div className="flex items-center gap-2 text-xs text-slate-500"><Clock size={14} /> {item.days} {item.days === 1 ? 'day' : 'days'} validity</div>
                <p className="text-xl font-bold text-slate-900">৳{item.price}<span className="text-[10px] font-medium text-slate-400"> BDT</span></p>
              </div>
              <div className="mt-4 flex items-center gap-2 rounded-lg bg-slate-50 px-3 py-2 text-[10px] text-slate-500"><Check size={13} className="text-emerald-600" /> Demo plan information only</div>
            </article>
          ))}
        </div>
        {packages.length === 0 && <p className="py-12 text-center text-sm text-slate-500">No demo packages match your selected filters.</p>}
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-bold text-slate-800">Data balance lookup</p>
          <p className="mt-2 text-[11px] leading-5 text-slate-500">Live subscriber balance is not connected to this page. Ask the AI Assistant to demonstrate the mock data balance lookup tool.</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-bold text-slate-800">Package activation</p>
          <p className="mt-2 text-[11px] leading-5 text-slate-500">Package purchase and activation are not supported. No payment or operator transaction will be made.</p>
        </div>
      </section>
    </div>
  )
}

