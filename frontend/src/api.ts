import type { Backtest, CityDetail, CitySummary } from './types'

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? ''

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`)
  if (!response.ok) throw new Error(`请求失败：${response.status}`)
  return response.json() as Promise<T>
}

export const api = {
  meta: () => request<{ disclaimer: string; data_updated_at: string; method: string }>('/api/meta'),
  cities: () => request<CitySummary[]>('/api/cities'),
  city: (id: string) => request<CityDetail>(`/api/cities/${id}`),
  backtest: () => request<Backtest>('/api/backtest'),
}

