import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { ErrorBanner, PageHeader } from '../components/UI'

export default function ModelAnalytics() {
  const [metrics, setMetrics] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    api.getModelMetrics()
      .then((res) => setMetrics(res))
      .catch(() => setError('Failed to load model evaluation metrics.'))
  }, [])

  const modelRows = metrics?.metrics
    ? Object.entries(metrics.metrics).map(([name, m]) => ({ name, ...m }))
    : []

  return (
    <div className="space-y-6">
      <PageHeader
        title="ML Model Analytics"
        subtitle="Genuine temporal test-set evaluation metrics (train <= 2018, test >= 2022) and SHAP feature importance."
      />

      <ErrorBanner message={error} />

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 text-xs text-slate-400">
            <tr>
              <th className="p-4">Model</th>
              <th className="p-4">Accuracy</th>
              <th className="p-4">Precision (Macro)</th>
              <th className="p-4">Recall (Macro)</th>
              <th className="p-4">Macro F1</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-200">
            {modelRows.map((row) => (
              <tr key={row.name} className="hover:bg-slate-800/30">
                <td className="p-4 font-medium capitalize">{row.name.replace('_', ' ')}</td>
                <td className="p-4">{row.accuracy}</td>
                <td className="p-4">{row.precision_macro}</td>
                <td className="p-4">{row.recall_macro}</td>
                <td className="p-4 font-semibold text-sky-400">{row.macro_f1}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
        <h3 className="text-sm font-medium text-slate-200 mb-4">
          Random Forest Feature Importance
        </h3>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={(metrics?.rf_feature_importance || []).slice(0, 10)} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis type="number" stroke="#94a3b8" fontSize={11} />
              <YAxis type="category" dataKey="feature" stroke="#94a3b8" fontSize={10} width={180} />
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', fontSize: 12 }} />
              <Bar dataKey="importance" fill="#8b5cf6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
