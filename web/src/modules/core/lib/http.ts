export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, init);
  const body = response.status === 204 ? undefined : await response.json();
  if (!response.ok) throw new Error(body.error ?? "Algo salió mal. Vuelve a intentarlo.");
  return body as T;
}

export function postJson(data: unknown): RequestInit {
  return {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  };
}
