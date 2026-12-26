import axios from 'axios'

export const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const client = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
})

export const api = {
  getHealth: () => client.get('/health').then((r) => r.data),
  getAnalyticsSummary: () => client.get('/analytics/summary').then((r) => r.data),
  getAnalyticsTrends: () => client.get('/analytics/trends').then((r) => r.data),
  getCityAnalytics: (city) => client.get(`/analytics/city/${encodeURIComponent(city)}`).then((r) => r.data),
  getHighwayAnalytics: () => client.get('/analytics/highway').then((r) => r.data),
  getCities: () => client.get('/cities').then((r) => r.data),
  predictRisk: (payload) => client.post('/predict', payload).then((r) => r.data),
  predictBatch: (records) => client.post('/predict/batch', { records }).then((r) => r.data),
  getHotspots: () => client.get('/hotspots').then((r) => r.data),
  detectHotspots: (payload) => client.post('/hotspots/detect', payload).then((r) => r.data),
  getModelMetrics: () => client.get('/model/metrics').then((r) => r.data),
  getHistory: (limit = 100) => client.get(`/history?limit=${limit}`).then((r) => r.data),
  getDatasets: () => client.get('/datasets').then((r) => r.data),
  uploadDataset: (formData) =>
    client.post('/datasets/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then((r) => r.data),
}
