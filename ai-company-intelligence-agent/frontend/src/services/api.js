import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const client = axios.create({
  baseURL: API_BASE,
  timeout: 120000, // 2 minutes for long-running analyses
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
client.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
client.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

export const apiService = {
  // ── Health ───────────────────────────────────────────────────────
  health: () => client.get('/health'),

  // ── Analysis ─────────────────────────────────────────────────────
  analyze: (data) => client.post('/analyze', data),
  quickAnalyze: (companyName, includeCompetitors = true) =>
    client.get(`/analyze/quick/${encodeURIComponent(companyName)}`, {
      params: { include_competitors: includeCompetitors },
    }),

  // ── Chat ─────────────────────────────────────────────────────────
  chat: (data) => client.post('/chat', data),

  // ── Documents ────────────────────────────────────────────────────
  uploadDocument: (formData) =>
    client.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  searchDocuments: (query, companyName = null, k = 5) =>
    client.get('/documents/search', {
      params: { query, company_name: companyName, k },
    }),
  getDocumentStats: () => client.get('/documents/stats'),

  // ── Reports ──────────────────────────────────────────────────────
  generateReport: (data) => client.post('/reports/generate', data),

  // ── Companies ────────────────────────────────────────────────────
  getCompanySuggestions: (query) =>
    client.get('/companies/suggestions', { params: { q: query } }),
}

export default client
