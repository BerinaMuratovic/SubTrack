export type HealthStatus = 'available' | 'database-unavailable' | 'backend-unavailable'

const TIMEOUT_MS = 10_000

/** Ask the backend whether it and the database are available. */
export async function fetchHealth(): Promise<HealthStatus> {
  try {
    const apiUrl: string | undefined = import.meta.env.VITE_API_URL
    if (!apiUrl) {
      throw new Error('VITE_API_URL is not set')
    }

    const response = await fetch(`${apiUrl}/health`, {
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
    const body = (await response.json()) as { status?: string; database?: string } | null

    if (response.status === 200 && body?.status === 'ok' && body.database === 'ok') {
      return 'available'
    }
    // The backend answers 503 on purpose when it cannot reach the database.
    if (response.status === 503 && body?.status === 'error' && body.database === 'unavailable') {
      return 'database-unavailable'
    }
    throw new Error(`Unexpected response with status ${response.status}`)
  } catch (error) {
    console.error('Health check failed:', error)
    return 'backend-unavailable'
  }
}
