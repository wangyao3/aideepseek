import type { ClipItem, Settings } from "../types"

const BASE = "/api"

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  })
  if (res.status === 204) return {} as T
  const data = await res.json()
  if (!res.ok) throw new Error(data.detail || "请求失败")
  return data
}

export function fetchClips(keyword?: string): Promise<ClipItem[]> {
  const params = keyword ? `?keyword=${encodeURIComponent(keyword)}` : ""
  return request<ClipItem[]>(`/clips${params}`)
}

export function copyClip(id: number): Promise<{ ok: boolean }> {
  return request(`/clips/${id}/copy`, { method: "POST" })
}

export function togglePin(id: number): Promise<{ ok: boolean }> {
  return request(`/clips/${id}/toggle-pin`, { method: "POST" })
}

export function deleteClip(id: number): Promise<{ ok: boolean }> {
  return request(`/clips/${id}`, { method: "DELETE" })
}

export function fetchSettings(): Promise<Settings> {
  return request<Settings>("/settings")
}

export function updateSettings(s: Settings): Promise<{ ok: boolean }> {
  return request("/settings", {
    method: "POST",
    body: JSON.stringify(s),
  })
}
