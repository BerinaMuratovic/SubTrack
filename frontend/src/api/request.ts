const TIMEOUT_MS = 10_000

const UNAVAILABLE = 'The backend cannot be reached or is not working correctly. Try again later.'

/** For invalid input, the backend names the field, but in technical words. */
const FIELD_MESSAGES: Record<string, string> = {
  email: 'Enter a valid email address.',
  password: 'The password must have 15 to 128 characters.',
  name: 'Enter a name with 1 to 50 characters.',
  service_name: 'Enter a name with 1 to 100 characters.',
  price: 'Enter a price such as 12.99. It can have 8 digits before the point and 2 after it.',
  renewal_date: 'Enter a renewal date from the years 2000 to 2100.',
  notes: 'The notes can have at most 2000 characters.',
  // The ID in the address of a page is not a number.
  subscription_id: 'This subscription does not exist.',
}

/** An error whose message can be shown on the page. */
export class RequestError extends Error {}

/** Return the message of an error that can be shown on the page. */
export function readError(error: unknown): string {
  return error instanceof RequestError ? error.message : 'Something went wrong.'
}

let reportExpiredLogin = () => {}

/** AuthProvider uses this to show a message when the login has expired. */
export function onExpiredLogin(report: () => void): void {
  reportExpiredLogin = report
}

/** Send a request that needs a login, and return the data of the answer. */
export async function request<T>(method: string, path: string, data?: object): Promise<T> {
  const response = await send(method, path, data)
  if (response.status === 401) {
    reportExpiredLogin()
  }
  return readData<T>(response)
}

/** Send a request. The browser adds the login cookie itself. */
export async function send(method: string, path: string, data?: object): Promise<Response> {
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

/** Return the data of a successful answer. Otherwise, throw an error with a message. */
export async function readData<T>(response: Response): Promise<T> {
  if (!response.ok) {
    throw new RequestError(await readMessage(response))
  }
  // 204 means success without any data, for example after deleting.
  return (response.status === 204 ? undefined : await response.json()) as T
}

/** Turn the backend's answer into a message for the page. */
async function readMessage(response: Response): Promise<string> {
  const body = (await response.json().catch(() => null)) as { detail?: unknown } | null
  if (typeof body?.detail === 'string') {
    return body.detail
  }
  if (response.status === 422 && Array.isArray(body?.detail)) {
    const names = (body.detail as { loc: unknown[] }[]).flatMap((problem) => problem.loc)
    const field = names.find((name) => String(name) in FIELD_MESSAGES)
    if (field !== undefined) {
      return FIELD_MESSAGES[String(field)]
    }
  }
  return UNAVAILABLE
}
