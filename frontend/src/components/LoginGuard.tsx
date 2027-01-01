import { Navigate, Outlet } from 'react-router'
import { useAuth } from '../auth.tsx'

/**
 * Show the pages inside only to logged-in users, or only to logged-out ones.
 * This makes the application easier to use. The protection is in the backend.
 */
function LoginGuard({ loggedIn }: { loggedIn: boolean }) {
  const { status } = useAuth()

  if (status === 'checking') {
    return (
      <main>
        <p role="status">Checking your login…</p>
      </main>
    )
  }
  if (status === 'unknown') {
    return (
      <main>
        <div className="card">
          <p>Your login cannot be checked right now.</p>
          <button onClick={() => window.location.reload()}>Try again</button>
        </div>
      </main>
    )
  }
  if ((status !== 'logged-out') !== loggedIn) {
    return <Navigate to={loggedIn ? '/login' : '/'} replace />
  }
  return <Outlet />
}

export default LoginGuard
