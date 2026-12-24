import { http } from './http'

export async function fetchDrivers(params = {}) {
    const { data } = await http.get('/people/drivers/', { params })
    return data
}

export async function fetchDriver(id, params = {}) {
    const { data } = await http.get(`/people/drivers/${id}/`, { params })
    return data
}

export async function fetchDriverClasses() {
    const { data } = await http.get('/people/driver-classes/')
    return data
}

export async function fetchPersons(params = {}) {
    const { data } = await http.get('/people/persons/', { params })
    return data
}

export async function createDriver(payload) {
    const { data } = await http.post('/people/drivers/', payload)
    return data
}