export type AuthStatus = { required: boolean; authenticated: boolean; private: boolean }
export type Entry = { id: number; text: string; created_at: number }

async function request<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const res = await fetch(`/api/${path}`, {
    method,
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    const detail = data?.detail
    throw new Error(typeof detail === "string" ? detail : (detail?.[0]?.msg ?? `The server answered ${res.status}`))
  }
  return data as T
}

export const api = {
  auth: () => request<AuthStatus>("auth"),
  unlock: (password: string) => request<AuthStatus>("auth/login", "POST", { password }),
  entries: () => request<Entry[]>("entries"),
  addEntry: (text: string) => request<Entry>("entries", "POST", { text }),
  removeEntry: (id: number) => request(`entries/${id}`, "DELETE"),
}
