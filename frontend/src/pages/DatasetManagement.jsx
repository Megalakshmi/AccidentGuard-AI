import { useEffect, useState } from 'react'
import axios from 'axios'
import {
  AlertTriangle,
  CheckCircle2,
  Database,
  FileSpreadsheet,
  Upload,
} from 'lucide-react'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

function formatBytes(bytes) {
  if (!bytes && bytes !== 0) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  let i = 0
  let val = bytes
  while (val >= 1024 && i < units.length - 1) {
    val /= 1024
    i += 1
  }
  return `${val.toFixed(i === 0 ? 0 : 2)} ${units[i]}`
}

export default function DatasetManagement() {
  const [datasets, setDatasets] = useState([])
  const [selected, setSelected] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [statusMsg, setStatusMsg] = useState(null)
  const [errorMsg, setErrorMsg] = useState(null)

  const fetchDatasets = async () => {
    try {
      const res = await axios.get(`${API_BASE}/datasets`)
      const list = res.data.datasets || []
      setDatasets(list)
      if (list.length > 0 && !selected) {
        setSelected(list[0])
      }
    } catch (err) {
      setErrorMsg('Could not load datasets from backend API.')
    }
  }

  useEffect(() => {
    fetchDatasets()
  }, [])

  const handleUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    setStatusMsg(null)
    setErrorMsg(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await axios.post(`${API_BASE}/datasets/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setStatusMsg(res.data.message || 'Dataset uploaded successfully.')
      setSelected(res.data.dataset)
      await fetchDatasets()
    } catch (err) {
      setErrorMsg(err.response?.data?.detail || 'Upload failed. Please check the file format.')
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  const validation = selected?.validation
  const preprocessing = selected?.preprocessing

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-slate-100">
            Dataset Management
          </h2>
          <p className="text-sm text-slate-400">
            Upload, validate, and preprocess Indian road accident CSV/Excel datasets.
          </p>
        </div>

        <label className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-sm font-medium cursor-pointer transition">
          <Upload className="w-4 h-4" />
          <span>{uploading ? 'Uploading...' : 'Upload CSV / Excel'}</span>
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={handleUpload}
            disabled={uploading}
            className="hidden"
          />
        </label>
      </div>

      {statusMsg && (
        <div className="flex items-center gap-2.5 p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-sm">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{statusMsg}</span>
        </div>
      )}

      {errorMsg && (
        <div className="flex items-center gap-2.5 p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Uploaded Datasets List */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-200">
            <Database className="w-4 h-4 text-rose-400" />
            <span>Uploaded Datasets ({datasets.length})</span>
          </div>

          {datasets.length === 0 ? (
            <p className="text-xs text-slate-400 py-6 text-center">
              No datasets uploaded yet. Upload a CSV or Excel file to begin.
            </p>
          ) : (
            <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
              {datasets.map((ds) => {
                const isActive = selected?.dataset_id === ds.dataset_id
                return (
                  <button
                    key={ds.dataset_id}
                    onClick={() => setSelected(ds)}
                    className={`w-full text-left p-3 rounded-xl border transition ${
                      isActive
                        ? 'border-rose-500/50 bg-rose-500/10'
                        : 'border-slate-800 bg-slate-950/50 hover:border-slate-700'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-medium text-slate-100 truncate">
                        {ds.original_filename}
                      </span>
                      <FileSpreadsheet className="w-4 h-4 text-slate-400 shrink-0" />
                    </div>
                    <div className="mt-1 flex items-center justify-between text-xs text-slate-400">
                      <span>{formatBytes(ds.file_size_bytes)}</span>
                      <span>{ds.validation?.total_records ?? 0} records</span>
                    </div>
                  </button>
                )
              })}
            </div>
          )}
        </div>

        {/* Validation & Preprocessing Details */}
        <div className="lg:col-span-2 space-y-6">
          {selected ? (
            <>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                  <p className="text-xs text-slate-400">Total Records</p>
                  <p className="text-xl font-semibold text-slate-100 mt-1">
                    {validation?.total_records ?? 0}
                  </p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                  <p className="text-xs text-slate-400">Valid Records</p>
                  <p className="text-xl font-semibold text-emerald-400 mt-1">
                    {validation?.valid_records ?? 0}
                  </p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                  <p className="text-xs text-slate-400">Duplicates</p>
                  <p className="text-xl font-semibold text-amber-400 mt-1">
                    {validation?.duplicate_records ?? 0}
                  </p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                  <p className="text-xs text-slate-400">Invalid Coords</p>
                  <p className="text-xl font-semibold text-rose-400 mt-1">
                    {validation?.invalid_coordinates ?? 0}
                  </p>
                </div>
              </div>

              <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-medium text-slate-200">
                    Preprocessing Status
                  </h3>
                  <span className="px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-300">
                    {preprocessing?.status || 'unknown'}
                  </span>
                </div>
                <ul className="space-y-1.5 text-xs text-slate-300 list-disc list-inside">
                  {(preprocessing?.actions_log || []).map((action, idx) => (
                    <li key={idx}>{action}</li>
                  ))}
                </ul>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
                  <h3 className="text-sm font-medium text-slate-200">
                    Available Columns ({validation?.available_features?.length ?? 0})
                  </h3>
                  <div className="flex flex-wrap gap-1.5">
                    {(validation?.available_features || []).map((col) => (
                      <span
                        key={col}
                        className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 text-xs font-mono"
                      >
                        {col}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
                  <h3 className="text-sm font-medium text-slate-200">
                    Missing Value Statistics
                  </h3>
                  {Object.keys(validation?.missing_values || {}).length === 0 ? (
                    <p className="text-xs text-emerald-400">No missing values detected.</p>
                  ) : (
                    <div className="space-y-2">
                      {Object.entries(validation.missing_values).map(([col, stats]) => (
                        <div
                          key={col}
                          className="flex items-center justify-between text-xs text-slate-300"
                        >
                          <span className="font-mono">{col}</span>
                          <span className="text-amber-300">
                            {stats.count} ({stats.percentage}%)
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </>
          ) : (
            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-10 text-center text-sm text-slate-400">
              Select a dataset or upload a new CSV/Excel file to view validation and preprocessing results.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
