import { readData, send } from './request.ts'

export type Account = { id: number; email: string }

// These requests use send, because a 401 does not mean here that a login has expired.

/** Return the account of the logged-in user, or null if nobody is logged in. */
export async function fetchAccount(): Promise<Account | null> {
  const response = await send('GET', '/auth/me')
  return response.status === 401 ? null : readData<Account>(response)
}

export async function register(email: string, password: string): Promise<Account> {
  return readData(await send('POST', '/auth/register', { email, password }))
}

export async function logIn(email: string, password: string): Promise<Account> {
  return readData(await send('POST', '/auth/login', { email, password }))
}

export async function logOut(): Promise<void> {
  return readData(await send('POST', '/auth/logout'))
}
