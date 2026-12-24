import { http } from './http'

export async function fetchBuses(params = {}) {
    const { data } = await http.get('/fleet/buses/', { params })
    return data
}

export async function fetchBus(id, params = {}) {
    const { data } = await http.get(`/fleet/buses/${id}/`, { params })
    return data
}

export async function fetchBusTypes() {
    const { data } = await http.get('/fleet/bus-types/')
    return data
}

export async function createBus(payload) {
    const { data } = await http.post('/fleet/buses/', payload)
    return data
}