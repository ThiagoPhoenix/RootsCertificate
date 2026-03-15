import axios from 'axios'
import type { TokenResponse, Equipment } from '../types'

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export const authService = {
  login: async (email: string, password: string): Promise<TokenResponse> => {
    const { data } = await api.post<TokenResponse>('/auth/login', { email, password })
    return data
  },
}

export const equipmentService = {
  list: async (params?: { category?: string; location?: string }): Promise<Equipment[]> => {
    const { data } = await api.get<Equipment[]>('/equipments', { params })
    return data
  },
  create: async (body: {
    name: string
    serial_number: string
    manufacturer: string
    location_onboard: string
    category: string
  }): Promise<Equipment> => {
    const { data } = await api.post<Equipment>('/equipments', body)
    return data
  },
}

export default api
