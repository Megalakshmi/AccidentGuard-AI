import { AlertTriangle } from 'lucide-react'

export const RISK_BADGE = {
  CRITICAL: 'bg-rose-500/15 text-rose-300 border-rose-500/40',
  HIGH: 'bg-amber-500/15 text-amber-300 border-amber-500/40',
  MODERATE: 'bg-sky-500/15 text-sky-300 border-sky-500/40',
  LOW: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40',
}

export function RiskBadge({ level }) {
  const cls = RISK_BADGE[level] || 'bg-slate-800 text-slate-300 border-slate-700'
  return (
    <span className={`px-2.5 py-0.5 rounded-full border text-[11px] font-medium ${cls}`}>
      {level || 'UNKNOWN'}
    </span>
  )
}

export function PageHeader({ title, subtitle, action }) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight text-slate-100">{title}</h2>
        {subtitle && <p className="text-sm text-slate-400 mt-0.5">{subtitle}</p>}
      </div>
      {action && <div>{action}</div>}
    </div>
  )
}

export function KpiCard({ label, value, icon: Icon, accent = 'text-sky-400', sublabel }) {
  return (
    <div className="rounded-2xl border border-slate-800/80 bg-slate-900/60 p-5 hover:border-slate-700/80 transition">
      <div className="flex items-center justify-between text-xs text-slate-400">
        <span>{label}</span>
        {Icon && <Icon className={`w-4 h-4 ${accent}`} />}
      </div>
      <p className="text-2xl font-semibold text-slate-100 mt-2">{value ?? '—'}</p>
      {sublabel && <p className="text-[11px] text-slate-500 mt-1">{sublabel}</p>}
    </div>
  )
}

export function SkeletonCard() {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5 animate-pulse">
      <div className="h-3 w-24 bg-slate-800 rounded" />
      <div className="h-7 w-32 bg-slate-800 rounded mt-3" />
    </div>
  )
}

export function ErrorBanner({ message }) {
  if (!message) return null
  return (
    <div className="flex items-center gap-2.5 p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
      <AlertTriangle className="w-4 h-4 shrink-0" />
      <span>{message}</span>
    </div>
  )
}
