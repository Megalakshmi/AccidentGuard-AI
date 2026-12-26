import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Info, Sparkles } from 'lucide-react'
import { api } from '../services/api'
import { ErrorBanner, PageHeader, RiskBadge } from '../components/UI'

export default function AccidentPrediction() {
  const [form, setForm] = useState({
    model_name: localStorage.getItem('ag_default_model') || 'random_forest',
    chainage_km: 496.5,
    hour: 22,
    day_of_week: 7,
    month: 6,
    road_feature: 2,
    road_condition: 3,
    weather_condition: 8,
    vehicle_type_v1: 1,
    multi_vehicle: 1,
  })
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleChange = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const data = await api.predictRisk({
        ...form,
        chainage_km: Number(form.chainage_km),
        hour: Number(form.hour),
        day_of_week: Number(form.day_of_week),
        month: Number(form.month),
        road_feature: Number(form.road_feature),
        road_condition: Number(form.road_condition),
        weather_condition: Number(form.weather_condition),
        vehicle_type_v1: Number(form.vehicle_type_v1),
        multi_vehicle: Number(form.multi_vehicle),
      })
      setResult(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Prediction failed. Check input values.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Accident Severity & Segment Risk Prediction"
        subtitle="Uses trained ML models on genuine highway crash features with SHAP explainability."
      />

      <div className="flex items-center gap-2.5 p-3.5 rounded-xl bg-sky-500/10 border border-sky-500/30 text-sky-300 text-xs">
        <Info className="w-4 h-4 shrink-0" />
        <span>
          Severity classification predicts crash severity (Codes 1–4) given a crash occurs. Segment risk
          score reflects historical crash frequency, not calibrated accident probability.
        </span>
      </div>

      <ErrorBanner message={error} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={handleSubmit} className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1">ML Model</label>
              <select
                value={form.model_name}
                onChange={(e) => handleChange('model_name', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              >
                <option value="random_forest">Random Forest</option>
                <option value="xgboost">XGBoost</option>
                <option value="decision_tree">Decision Tree</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Highway Chainage (km)</label>
              <input
                type="number"
                step="0.1"
                min="0"
                max="5000"
                value={form.chainage_km}
                onChange={(e) => handleChange('chainage_km', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Hour (0–23)</label>
              <input
                type="number"
                min="0"
                max="23"
                value={form.hour}
                onChange={(e) => handleChange('hour', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Day of Week (1–7)</label>
              <input
                type="number"
                min="1"
                max="7"
                value={form.day_of_week}
                onChange={(e) => handleChange('day_of_week', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Month (1–12)</label>
              <input
                type="number"
                min="1"
                max="12"
                value={form.month}
                onChange={(e) => handleChange('month', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Multi-Vehicle (0 or 1)</label>
              <select
                value={form.multi_vehicle}
                onChange={(e) => handleChange('multi_vehicle', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              >
                <option value={0}>Single Vehicle (0)</option>
                <option value={1}>Multi-Vehicle (1)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Road Feature Code</label>
              <input
                type="number"
                min="0"
                value={form.road_feature}
                onChange={(e) => handleChange('road_feature', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Weather Condition Code</label>
              <input
                type="number"
                min="0"
                value={form.weather_condition}
                onChange={(e) => handleChange('weather_condition', e.target.value)}
                className="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-sm text-slate-100"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-sky-600 to-violet-600 hover:from-sky-500 hover:to-violet-500 text-white text-sm font-medium transition disabled:opacity-50"
          >
            <Sparkles className="w-4 h-4" />
            <span>{loading ? 'Running Prediction & SHAP...' : 'Predict Severity & Risk'}</span>
          </button>
        </form>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 space-y-5">
          {result ? (
            <>
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                  <p className="text-xs text-slate-400">Predicted Severity</p>
                  <p className="text-lg font-semibold text-slate-100 mt-1">
                    {result.predicted_severity_label}
                  </p>
                </div>
                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                  <p className="text-xs text-slate-400">Segment Relative Risk</p>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="text-lg font-semibold text-slate-100">
                      {result.segment_relative_risk_score}
                    </span>
                    <RiskBadge level={result.segment_risk_level} />
                  </div>
                </div>
              </div>

              <div>
                <h3 className="text-sm font-medium text-slate-200 mb-3">
                  SHAP Top Contributing Features
                </h3>
                <div className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={result.top_contributing_factors || []} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                      <XAxis type="number" stroke="#94a3b8" fontSize={11} />
                      <YAxis type="category" dataKey="feature" stroke="#94a3b8" fontSize={10} width={140} />
                      <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', fontSize: 12 }} />
                      <Bar dataKey="shap_value" fill="#38bdf8" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          ) : (
            <div className="h-full flex items-center justify-center text-sm text-slate-400 py-16 text-center">
              Submit highway parameters on the left to compute severity prediction, segment risk, and SHAP explanations.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
