import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, register as apiRegister, refreshToken, fetchMe } from '@/api/auth'

const ACCESS_KEY = 'access_token'
const REFRESH_KEY = 'refresh_token'

export const useAuthStore = defineStore('auth', () => {
    const access = ref(localStorage.getItem(ACCESS_KEY) || '')
    const refresh = ref(localStorage.getItem(REFRESH_KEY) || '')
    const user = ref(null)

    const isAuthenticated = computed(() => Boolean(access.value))

    function setTokens(data) {
        access.value = data.access
        refresh.value = data.refresh
        localStorage.setItem(ACCESS_KEY, data.access)
        localStorage.setItem(REFRESH_KEY, data.refresh)
    }

    function clear() {
        access.value = ''
        refresh.value = ''
        user.value = null
        localStorage.removeItem(ACCESS_KEY)
        localStorage.removeItem(REFRESH_KEY)
    }

    async function login(username, password) {
        const data = await apiLogin(username, password)
        setTokens(data)
        await loadMe()
    }

    async function register(payload) {
        await apiRegister(payload)
        await login(payload.username, payload.password)
    }

    async function loadMe() {
        if (!access.value) return null
        user.value = await fetchMe()
        return user.value
    }

    async function refreshAccess() {
        if (!refresh.value) throw new Error('Нет refresh-токена')
        const data = await refreshToken(refresh.value)
        access.value = data.access
        localStorage.setItem(ACCESS_KEY, data.access)
        return data.access
    }

    function logout() {
        clear()
    }

    return {
        access,
        refresh,
        user,
        isAuthenticated,
        login,
        register,
        loadMe,
        refreshAccess,
        logout,
    }
})