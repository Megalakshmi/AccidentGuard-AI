import { useEffect, useState } from 'react'
import { Search } from 'lucide-react'
import { api } from '../services/api'
import { ErrorBanner, PageHeader, RiskBadge } from '../components/UI'

export default function PredictionHistory() {
  const [items, setItems] = useState([])
  const [search, setSearch] = useState('')
  const [modelFilter, setModelFilter] = useState('all')
  const [page, setPage] = useState(1)
  const [error, setError] = useState(null)
  const pageSize = 10

  useEffect(() => {
    api.getHistory(200)
      .then((res) => setItems(res.history || []))
      .catch(() => setError('Failed to load prediction history.'))
  }, [])

  const filtered = items.filter((item) => {
    const matchesModel = modelFilter === 'all' || item.model_used === modelFilter
    const matchesSearch =
      !search ||
      String(item.chainage_km).includes(search) ||
      item.predicted_severity_label.toLowerCase().includes(search.toLowerCase()) ||
      item.segment_risk_level.toLowerCase().includes(search.toLowerCase())
    return matchesModel && matchesSearch
  })

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize))
  const paged = filtered.slice((page - 1) * pageSize, page * pageSize)

  return (
    <div className="space-y-6">
      <PageHeader
        title="Prediction History"
        subtitle="SQLite-persisted severity predictions, segment risk scores, and SHAP explanations."
      />

      <ErrorBanner message={error} />

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search by chainage, severity, or risk level..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value)
              setPage(1)
            }}
            className="w-full rounded-xl bg-slate-900 border border-slate-800 pl-9 pr-3 py-2 text-sm text-slate-100"
          />
        </div>
        <select
          value={modelFilter}
          onChange={(e) => {
            setModelFilter(e.target.value)
            setPage(1)
          }}
          className="rounded-xl bg-slate-900 border border-slate-800 px-3 py-2 text-sm text-slate-100"
        >
          <option value="all">All Models</option>
          <option value="random_forest">Random Forest</option>
          <option value="xgboost">XGBoost</option>
          <option value="decision_tree">Decision Tree</option>
        </select>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 text-xs text-slate-400">
            <tr>
              <th className="p-4">ID</th>
              <th className="p-4">Model</th>
              <th className="p-4">Chainage (km)</th>
              <th className="p-4">Severity</th>
              <th className="p-4">Segment Risk</th>
              <th className="p-4">Top SHAP Factor</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-200">
            {paged.length === 0 ? (
              <tr>
                <td colSpan={6} className="p-8 text-center text-slate-400">
                  No predictions recorded yet. Run a prediction on the Accident Prediction page.
                </td>
              </tr>
            ) : (
              paged.map((row) => (
                <tr key={row.id} className="hover:bg-slate-800/30">
                  <td className="p-4 text-slate-400">#{row.id}</td>
                  <td className="p-4 capitalize">{row.model_used.replace('_', ' ')}</td>
                  <td className="p-4">{row.chainage_km} km</td>
                  <td className="p-4">{row.predicted_severity_label}</td>
                  <td className="p-4">
                    <RiskBadge level={row.segment_risk_level} />
                  </td>
                  <td className="p-4 text-xs text-slate-400 font-mono">
                    {row.top_contributing_factors?.[0]?.feature || '—'}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between text-xs text-slate-400">
        <span>
          Showing {paged.length} of {filtered.length} records
        </span>
        <div className="flex gap-2">
          <button
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
            className="px-3 py-1.5 rounded-lg border border-slate-800 bg-slate-900 disabled:opacity-40"
          >
            Previous
          </button>
          <button
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
            className="px-3 py-1.5 rounded-lg border border-slate-800 bg-slate-900 disabled:opacity-40"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  )
}
