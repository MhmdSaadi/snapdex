export const backendUrl = (
  process.env.BACKEND_URL ?? "http://localhost:8000"
).replace(/\/+$/, "")

export class BackendError extends Error {
  status?: number

  constructor(message: string, options?: ErrorOptions & { status?: number }) {
    super(message, options)
    this.name = "BackendError"
    this.status = options?.status
  }
}

export async function backendRequest<T>(
  path: string,
  init?: RequestInit,
  options?: { timeoutMs?: number }
): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${backendUrl}${path}`, {
      ...init,
      cache: "no-store",
      headers: {
        Accept: "application/json",
        ...init?.headers,
      },
      signal: AbortSignal.timeout(options?.timeoutMs ?? 15000),
    })
  } catch (error) {
    throw new BackendError("The screenshot service is unreachable.", {
      cause: error,
    })
  }

  if (!response.ok) {
    let message = `The screenshot service responded with ${response.status}.`
    try {
      const body = await response.json()
      if (typeof body?.detail === "string") {
        message = body.detail
      }
    } catch {
      // keep generic message
    }
    throw new BackendError(message, { status: response.status })
  }

  return (await response.json()) as T
}
