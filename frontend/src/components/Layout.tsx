import { NavLink, Outlet, useLocation } from 'react-router'
import { logOut, type Account } from '../api/auth.ts'
import { useAuth } from '../auth.tsx'
import { useAction } from '../useAction.ts'

/** The navigation at the top of every page with a login. */
function Layout() {
  const { pathname } = useLocation()
  const { status, setStatus } = useAuth()
  const { isRunning, error, run } = useAction()
  // LoginGuard shows these pages only to logged-in users.
  const account = status as Account

  async function handleLogOut() {
    await logOut()
    setStatus('logged-out')
  }

  return (
    <>
      <header>
        <div className="bar">
          <span className="brand">SubTrack</span>
          <nav>
            {/* NavLink marks the current page. */}
            <NavLink to="/" end>
              Dashboard
            </NavLink>
            <NavLink to="/subscriptions">Subscriptions</NavLink>
            <NavLink to="/renewals">Renewals</NavLink>
            <NavLink to="/categories">Categories</NavLink>
          </nav>
          <div className="account">
            <span>{account.email}</span>
            <button onClick={() => run(handleLogOut)} disabled={isRunning}>
              Log out
            </button>
          </div>
        </div>
      </header>
      <main>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        {/* With another key, React starts a new page and keeps nothing of the old one. */}
        <Outlet key={pathname} />
      </main>
    </>
  )
}

export default Layout
