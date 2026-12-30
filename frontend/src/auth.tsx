import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { fetchAccount, type Account } from './api/auth.ts'

/** Unknown means that the backend or the database could not answer. */
type LoginStatus = 'checking' | 'unknown' | 'logged-out' | Account

type Auth = {
  status: LoginStatus
  setStatus: (status: LoginStatus) => void
}

const AuthContext = createContext<Auth | null>(null)

/** The only place that knows the login status. All pages inside can read it. */
export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<LoginStatus>('checking')

  // Ask the backend once, when the page loads. JavaScript cannot read the cookie.
  useEffect(() => {
    let isOutdated = false
    fetchAccount().then(
      (account) => !isOutdated && setStatus(account ?? 'logged-out'),
      () => !isOutdated && setStatus('unknown'),
    )
    return () => {
      isOutdated = true
    }
  }, [])

  return <AuthContext value={{ status, setStatus }}>{children}</AuthContext>
}

export function useAuth(): Auth {
  const auth = useContext(AuthContext)
  if (auth === null) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return auth
}
