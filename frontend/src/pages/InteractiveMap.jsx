import { useEffect, useRef, useState } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { Info } from 'lucide-react'
import { api } from '../services/api'
import { ErrorBanner, PageHeader } from '../components/UI'

// Verified city center coordinates for major Indian cities in the 2024 cities dataset
const CITY_COORDS = {
  Chennai: [13.0827, 80.2707],
  Bengaluru: [12.9716, 77.5946],
  Delhi: [28.6139, 77.209],
  Mumbai: [19.076, 72.8777],
  Hyderabad: [17.385, 78.4867],
  Kolkata: [22.5726, 88.3639],
  Pune: [18.5204, 73.8567],
  Ahmedabad: [23.0225, 72.5714],
  Jaipur: [26.9124, 75.7873],
  Kochi: [9.9312, 76.2673],
}

export default function InteractiveMap() {
  const mapRef = useRef(null)
  const mapInstance = useRef(null)
  const [cities, setCities] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    setLoading(true)
    api.getCities()
      .then((res) => setCities(res.cities || []))
      .catch(() => setError('Failed to load city statistics.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (!mapRef.current || mapInstance.current) return
    const map = L.map(mapRef.current, { zoomControl: true }).setView([20.5937, 78.9629], 5)
    const tileLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 19,
    })
    tileLayer.on('tileerror', () => {
      setError('Some OpenStreetMap tiles failed to load. Please check your internet connection.')
    })
    tileLayer.addTo(map)
    mapInstance.current = map
    setTimeout(() => map.invalidateSize(), 150)
    return () => {
      map.remove()
      mapInstance.current = null
    }
  }, [])

  useEffect(() => {
    const map = mapInstance.current
    if (!map || cities.length === 0) return

    cities.forEach((c) => {
      const coords = CITY_COORDS[c.city]
      if (!coords) return
      const radius = Math.max(8, Math.min(26, Math.sqrt(c.accidents_2024 || 100) / 3))
      L.circleMarker(coords, {
        radius,
        color: '#38bdf8',
        fillColor: '#f43f5e',
        fillOpacity: 0.65,
        weight: 1.5,
      })
        .bindPopup(
          `<div style="font-size:12px;">
            <strong>${c.city}</strong><br/>
            2024 Accidents: ${c.accidents_2024?.toLocaleString()}<br/>
            2024 Killed: ${c.killed_2024?.toLocaleString()}<br/>
            2024 Injured: ${c.injured_2024?.toLocaleString()}
          </div>`
        )
        .addTo(map)
    })
  }, [cities])

  return (
    <div className="space-y-6">
      <PageHeader
        title="Interactive India City Map"
        subtitle="Visualizing 2024 road accident statistics for major Indian cities."
      />

      <div className="flex items-center gap-2.5 p-3.5 rounded-xl bg-sky-500/10 border border-sky-500/30 text-sky-300 text-xs">
        <Info className="w-4 h-4 shrink-0" />
        <span>
          GPS Limitation: ETP_4_New_Data_Accidents.csv uses highway chainage (km) without GPS coordinates.
          This map displays verified city-level statistics only and does not invent GPS coordinates.
        </span>
      </div>

      <ErrorBanner message={error} />

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 overflow-hidden relative">
        {loading && (
          <div className="absolute inset-0 z-10 flex items-center justify-center bg-slate-950/70 text-sm text-slate-300">
            Loading city statistics &amp; OpenStreetMap tiles...
          </div>
        )}
        <div ref={mapRef} className="h-[520px] w-full z-0" />
      </div>
    </div>
  )
}
