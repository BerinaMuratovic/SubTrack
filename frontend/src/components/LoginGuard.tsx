import { Navigate, Outlet } from 'react-router'
import { useAuth } from '../auth.tsx'

/**
 * Show the pages inside only to logged-in users, or only to logged-out ones.
 * This makes the application easier to use. The protection is in the backend.
 */
function LoginGuard({ loggedIn }: { loggedIn: boolean }) {
  const { status } = useAuth()

  if (status === 'checking') {
    return <p>Checking your login…</p>
  }
  if (status === 'unknown') {
    return <p>Your login cannot be checked right now. Reload the page to try again.</p>
  }
  if ((status !== 'logged-out') !== loggedIn) {
    return <Navigate to={loggedIn ? '/login' : '/'} replace />
  }
  return <Outlet />
}

export default LoginGuard
