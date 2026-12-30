export type Account = { id: number; email: string }

const TIMEOUT_MS = 10_000

/** An error whose message can be shown on the page. */
export class RequestError extends Error {}

/** Return the account of the logged-in user, or null if nobody is logged in. */
export async function fetchAccount(): Promise<Account | null> {
  const response = await send('GET', '/auth/me')
  return response.status === 401 ? null : readAccount(response)
}

export async function register(email: string, password: string): Promise<Account> {
  return readAccount(await send('POST', '/auth/register', { email, password }))
}

export async function logIn(email: string, password: string): Promise<Account> {
  return readAccount(await send('POST', '/auth/login', { email, password }))
}

export async function logOut(): Promise<void> {
  const response = await send('POST', '/auth/logout')
  if (!response.ok) {
    throw new RequestError(await readMessage(response))
  }
}

/** Send a request. The browser adds the login cookie itself. */
async function send(method: string, path: string, data?: object): Promise<Response> {
  try {
    return await fetch(`${import.meta.env.VITE_API_URL}${path}`, {
      method,
      headers: data && { 'Content-Type': 'application/json' },
      body: data && JSON.stringify(data),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
  } catch {
    throw new RequestError('The backend cannot be reached. Try again later.')
  }
}

async function readAccount(response: Response): Promise<Account> {
  if (!response.ok) {
    throw new RequestError(await readMessage(response))
  }
  return (await response.json()) as Account
}

/** Turn the backend's answer into a message for the page. */
async function readMessage(response: Response): Promise<string> {
  const body = (await response.json().catch(() => null)) as { detail?: unknown } | null
  if (typeof body?.detail === 'string') {
    return body.detail
  }
  // For invalid input, the backend names each field, but in technical words.
  if (response.status === 422 && Array.isArray(body?.detail)) {
    const fields = (body.detail as { loc: unknown[] }[]).flatMap((problem) => problem.loc)
    if (fields.includes('email')) {
      return 'Enter a valid email address.'
    }
    if (fields.includes('password')) {
      return 'The password must have 15 to 128 characters.'
    }
  }
  return 'The backend cannot be reached or is not working correctly. Try again later.'
}
