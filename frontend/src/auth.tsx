import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { fetchAccount, type Account } from './api/auth.ts'
import { onExpiredLogin } from './api/request.ts'
import ExpiredLogin from './components/ExpiredLogin.tsx'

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
  const [hasExpired, setHasExpired] = useState(false)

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

  // Any later request can show that the login has expired.
  useEffect(() => onExpiredLogin(() => setHasExpired(true)), [])

  function goToLogin() {
    setHasExpired(false)
    // LoginGuard then opens the login page.
    setStatus('logged-out')
  }

  return (
    <AuthContext value={{ status, setStatus }}>
      {children}
      {hasExpired && <ExpiredLogin onConfirm={goToLogin} />}
    </AuthContext>
  )
}

export function useAuth(): Auth {
  const auth = useContext(AuthContext)
  if (auth === null) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return auth
}
