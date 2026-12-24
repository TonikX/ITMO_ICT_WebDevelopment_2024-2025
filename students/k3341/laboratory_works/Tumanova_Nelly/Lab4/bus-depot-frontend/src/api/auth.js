import { http } from './http'

export async function login(username, password) {
    const { data } = await http.post('/auth/login/', { username, password })
    return data
}

export async function register(payload) {
    const { data } = await http.post('/auth/register/', payload)
    return data
}

export async function refreshToken(refresh) {
    const { data } = await http.post('/auth/refresh/', { refresh })
    return data
}

export async function fetchMe() {
    const { data } = await http.get('/auth/me/')
    return data
}

export async function updateMe(payload) {
    const { data } = await http.patch('/auth/me/', payload)
    return data
}