import { useEffect, useState } from 'react'
import axios from 'axios'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { Flame, Info } from 'lucide-react'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const RISK_BADGE = {
  CRITICAL: 'bg-rose-500/20 text-rose-300 border-rose-500/40',
  HIGH: 'bg-amber-500/20 text-amber-300 border-amber-500/40',
  MODERATE: 'bg-sky-500/20 text-sky-300 border-sky-500/40',
  LOW: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40',
}

export default function HotspotDetection() {
  const [data, setData] = useState(null)

  useEffect(() => {
    axios.get(`${API_BASE}/hotspots`).then((res) => setData(res.data)).catch(() => {})
  }, [])

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight text-slate-100">
          Highway Chainage-Based Hotspot Detection
        </h2>
        <p className="text-sm text-slate-400">
          DBSCAN and K-Means clustering on highway chainage (km) — no GPS coordinates fabricated.
        </p>
      </div>

      <div className="flex items-center gap-2.5 p-3.5 rounded-xl bg-sky-500/10 border border-sky-500/30 text-sky-300 text-xs">
        <Info className="w-4 h-4 shrink-0" />
        <span>
          Note: ETP_4_New_Data_Accidents.csv records highway chainage (km) rather than GPS latitude/longitude.
          Hotspots represent 1D road-corridor concentrations.
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
          <h3 className="text-sm font-medium text-slate-200 mb-4">
            Top 10 Accident-Prone 5 km Segments
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.top_10_segments || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="segment_label" stroke="#94a3b8" fontSize={10} interval={0} angle={-20} textAnchor="end" height={50} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', fontSize: 12 }} />
                <Bar dataKey="accident_count" fill="#f43f5e" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-200">
            <Flame className="w-4 h-4 text-rose-400" />
            <span>DBSCAN Clusters ({data?.dbscan_clusters?.length ?? 0})</span>
          </div>
          <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
            {(data?.dbscan_clusters || []).map((c) => (
              <div key={c.cluster_id} className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800 text-xs">
                <div>
                  <p className="font-medium text-slate-100">
                    Cluster #{c.cluster_id} ({c.chainage_start_km}–{c.chainage_end_km} km)
                  </p>
                  <p className="text-slate-400">{c.accident_count} crashes · Score {c.relative_risk_score}</p>
                </div>
                <span className={`px-2 py-0.5 rounded-full border text-[11px] font-medium ${RISK_BADGE[c.risk_category] || ''}`}>
                  {c.risk_category}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
        <h3 className="text-sm font-medium text-slate-200">
          K-Means Corridor Clusters ({data?.kmeans_clusters?.length ?? 0})
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {(data?.kmeans_clusters || []).map((c) => (
            <div key={c.cluster_id} className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 text-xs space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-medium text-slate-100">K-Means #{c.cluster_id}</span>
                <span className={`px-2 py-0.5 rounded-full border text-[10px] font-medium ${RISK_BADGE[c.risk_category] || ''}`}>
                  {c.risk_category}
                </span>
              </div>
              <p className="text-slate-400">Range: {c.chainage_start_km}–{c.chainage_end_km} km</p>
              <p className="text-slate-300">{c.accident_count} crashes · Score {c.relative_risk_score}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
