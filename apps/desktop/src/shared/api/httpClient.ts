export const API_BASE_URL = import.meta.env.DEV ? "" : "http://127.0.0.1:9001";

export function apiUrl(path: string): string {
  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }
  if (path.startsWith("/api/") || path.startsWith("/uploads/")) {
    return `${API_BASE_URL}${path}`;
  }
  return path;
}

export async function fetchJson<T>(input: string, init?: RequestInit): Promise<T> {
  const response = await fetch(apiUrl(input), init);
  const body = await response.text();

  if (!body.trim()) {
    throw new Error(
      `A API respondeu vazia (${response.status}). Verifique se o backend está ativo.`
    );
  }

  let data: unknown;
  try {
    data = JSON.parse(body);
  } catch {
    throw new Error(`A API respondeu em formato inválido (${response.status}).`);
  }

  if (!response.ok) {
    const message =
      typeof data === "object" && data !== null && "erro" in data
        ? String((data as { erro: unknown }).erro)
        : `Erro HTTP ${response.status}`;
    throw new Error(message);
  }

  return data as T;
}

export function apiGet<T>(path: string, signal?: AbortSignal): Promise<T> {
  return fetchJson<T>(path, { method: "GET", signal });
}

export function apiPost<T>(path: string, body?: unknown): Promise<T> {
  return fetchJson<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
}

export function apiPut<T>(path: string, body?: unknown): Promise<T> {
  return fetchJson<T>(path, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
}

export function apiPatch<T>(path: string, body?: unknown): Promise<T> {
  return fetchJson<T>(path, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
}

export function apiDelete<T>(path: string): Promise<T> {
  return fetchJson<T>(path, { method: "DELETE" });
}

export function apiUpload<T>(path: string, formData: FormData): Promise<T> {
  return fetchJson<T>(path, {
    method: "POST",
    body: formData,
  });
}
