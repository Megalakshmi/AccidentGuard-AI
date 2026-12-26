import { lazy, Suspense } from 'react'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import AppShell from './components/AppShell'

const AnalyticsDashboard = lazy(() => import('./pages/AnalyticsDashboard'))
const AccidentPrediction = lazy(() => import('./pages/AccidentPrediction'))
const HotspotDetection = lazy(() => import('./pages/HotspotDetection'))
const InteractiveMap = lazy(() => import('./pages/InteractiveMap'))
const CityAnalytics = lazy(() => import('./pages/CityAnalytics'))
const DatasetManagement = lazy(() => import('./pages/DatasetManagement'))
const ModelAnalytics = lazy(() => import('./pages/ModelAnalytics'))
const PredictionHistory = lazy(() => import('./pages/PredictionHistory'))
const SettingsPage = lazy(() => import('./pages/SettingsPage'))
const AboutPage = lazy(() => import('./pages/AboutPage'))

function PageLoader() {
  return (
    <div className="p-8 text-sm text-slate-400 animate-pulse">Loading module...</div>
  )
}

function App() {
  return (
    <BrowserRouter>
      <AppShell>
        <Suspense fallback={<PageLoader />}>
          <Routes>
            <Route path="/" element={<AnalyticsDashboard />} />
            <Route path="/predict" element={<AccidentPrediction />} />
            <Route path="/hotspots" element={<HotspotDetection />} />
            <Route path="/map" element={<InteractiveMap />} />
            <Route path="/cities" element={<CityAnalytics />} />
            <Route path="/datasets" element={<DatasetManagement />} />
            <Route path="/models" element={<ModelAnalytics />} />
            <Route path="/history" element={<PredictionHistory />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/about" element={<AboutPage />} />
          </Routes>
        </Suspense>
      </AppShell>
    </BrowserRouter>
  )
}

export default App
