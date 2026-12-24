import { http } from './http'

export async function fetchRoutes() {
    const { data } = await http.get('/routes/routes/')
    return data
}

export async function fetchRouteDay(id, onDate) {
    const { data } = await http.get(`/routes/routes/${id}/day/`, {
        params: { on_date: onDate },
    })
    return data
}

export async function fetchDirection(id) {
    const { data } = await http.get(`/routes/directions/${id}/`)
    return data
}