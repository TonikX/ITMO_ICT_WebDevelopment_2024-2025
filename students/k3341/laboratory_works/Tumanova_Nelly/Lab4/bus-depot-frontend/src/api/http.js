import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

export const http = axios.create({
    baseURL: '/api',
    headers: { 'Content-Type': 'application/json' },
})

http.interceptors.request.use((config) => {
    const auth = useAuthStore()
    if (auth.access) {
        config.headers.Authorization = `Bearer ${auth.access}`
    }
    return config
})

http.interceptors.response.use(
    (res) => res,
    async (err) => {
        const auth = useAuthStore()
        const original = err.config

        if (err.response?.status === 401 && !original._retry && auth.refresh) {
            original._retry = true
            try {
                await auth.refreshAccess()
                original.headers.Authorization = `Bearer ${auth.access}`
                return http(original)
            } catch (e) {
                auth.logout()
                window.location.href = '/login'
            }
        }

        const data = err.response?.data
        const message =
            (typeof data === 'string' && data) ||
            data?.detail ||
            (data && Object.values(data).flat().join(' ')) ||
            'Ошибка запроса'
        return Promise.reject(new Error(message))
    },
)