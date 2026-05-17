import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30_000, // 30 s — analytics endpoints can be slow
})

// ─── Request interceptor ──────────────────────────────────────────────────────
apiClient.interceptors.request.use(
  (config) => {
    // Attach auth token here when authentication is added (Phase 12)
    return config
  },
  (error) => Promise.reject(error),
)

// ─── Response interceptor ─────────────────────────────────────────────────────
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // Server responded with a non-2xx status
      const message: string =
        error.response.data?.detail ?? error.response.statusText ?? 'Unknown error'
      console.error(`[API] ${error.response.status}: ${message}`)
    } else if (error.request) {
      // Request was made but no response received
      console.error('[API] No response received — is the backend running?')
    } else {
      console.error('[API] Request setup error:', error.message)
    }
    return Promise.reject(error)
  },
)

export default apiClient
