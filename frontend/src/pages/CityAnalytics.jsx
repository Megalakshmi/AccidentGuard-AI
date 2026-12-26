import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { ErrorBanner, KpiCard, PageHeader } from '../components/UI'

export default function CityAnalytics() {
  const [cities, setCities] = useState([])
  const [selectedCity, setSelectedCity] = useState('Chennai')
  const [cityData, setCityData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    api.getCities()
      .then((res) => setCities(res.cities || []))
      .catch(() => setError('Failed to load cities list.'))
  }, [])

  useEffect(() => {
    if (!selectedCity) return
    api.getCityAnalytics(selectedCity)
      .then((res) => setCityData(res))
      .catch(() => setError(`Could not load analytics for ${selectedCity}.`))
  }, [selectedCity])

  const stats = cityData?.city_2024_stats

  return (
    <div className="space-y-6">
      <PageHeader
        title="City Analytics"
        subtitle="Compare 2023–2024 accidents, fatalities, and injuries across Indian cities."
        action={
          <select
            value={selectedCity}
            onChange={(e) => setSelectedCity(e.target.value)}
            className="rounded-xl bg-slate-900 border border-slate-800 px-3.5 py-2 text-sm text-slate-100"
          >
            {cities.map((c) => (
              <option key={c.city} value={c.city}>
                {c.city}
              </option>
            ))}
          </select>
        }
      />

      <ErrorBanner message={error} />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard label="2024 Accidents" value={stats?.accidents_2024?.toLocaleString()} />
        <KpiCard label="2023 Accidents" value={stats?.accidents_2023?.toLocaleString()} />
        <KpiCard label="2024 Fatalities" value={stats?.killed_2024?.toLocaleString()} accent="text-rose-400" />
        <KpiCard label="2024 Injured" value={stats?.injured_2024?.toLocaleString()} accent="text-amber-400" />
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
        <h3 className="text-sm font-medium text-slate-200 mb-4">
          Top 15 Cities by 2024 Accidents
        </h3>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={cities.slice(0, 15)}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="city" stroke="#94a3b8" fontSize={10} interval={0} angle={-25} textAnchor="end" height={60} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', fontSize: 12 }} />
              <Bar dataKey="accidents_2024" fill="#38bdf8" radius={[4, 4, 0, 0]} />
              <Bar dataKey="killed_2024" fill="#f43f5e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
