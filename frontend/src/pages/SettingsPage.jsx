import { useEffect, useState } from 'react'
import { CheckCircle2 } from 'lucide-react'
import { api, API_BASE } from '../services/api'
import { PageHeader } from '../components/UI'

export default function SettingsPage() {
  const [defaultModel, setDefaultModel] = useState(
    localStorage.getItem('ag_default_model') || 'random_forest'
  )
  const [health, setHealth] = useState(null)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    api.getHealth().then(setHealth).catch(() => setHealth({ status: 'unreachable' }))
  }, [])

  const handleSave = () => {
    localStorage.setItem('ag_default_model', defaultModel)
    setSaved(true)
    setTimeout(() => setSaved(false), 2500)
  }

  return (
    <div className="space-y-6 max-w-2xl">
      <PageHeader title="Settings" subtitle="Configure default ML model and verify backend connectivity." />

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 space-y-4">
        <div>
          <p className="text-xs text-slate-400">Backend API Endpoint</p>
          <p className="text-sm font-mono text-slate-200 mt-1">{API_BASE}</p>
          <p className="text-xs text-emerald-400 mt-1">
            Status: {health?.status || 'checking...'}
          </p>
        </div>

        <div>
          <label className="block text-xs text-slate-400 mb-1">Default Prediction Model</label>
          <select
            value={defaultModel}
            onChange={(e) => setDefaultModel(e.target.value)}
            className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
          >
            <option value="random_forest">Random Forest</option>
            <option value="xgboost">XGBoost</option>
            <option value="decision_tree">Decision Tree</option>
          </select>
        </div>

        <button
          onClick={handleSave}
          className="px-4 py-2 rounded-xl bg-sky-600 hover:bg-sky-500 text-white text-sm font-medium transition"
        >
          Save Preferences
        </button>

        {saved && (
          <div className="flex items-center gap-2 text-xs text-emerald-400">
            <CheckCircle2 className="w-4 h-4" />
            <span>Preferences saved.</span>
          </div>
        )}
      </div>
    </div>
  )
}
