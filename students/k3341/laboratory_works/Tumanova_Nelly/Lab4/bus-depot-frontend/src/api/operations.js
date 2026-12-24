import { http } from './http'

export async function fetchFlights(params = {}) {
    const { data } = await http.get('/operations/flights/', { params })
    return data
}

export async function fetchDriverBus(params = {}) {
    const { data } = await http.get('/operations/driver-bus/', { params })
    return data
}

export async function createFlight(payload) {
    const { data } = await http.post('/operations/flights/', payload)
    return data
}

export async function updateFlight(id, payload) {
    const { data } = await http.patch(`/operations/flights/${id}/`, payload)
    return data
}