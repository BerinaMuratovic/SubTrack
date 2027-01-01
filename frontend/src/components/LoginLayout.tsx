import { Outlet } from 'react-router'

/** The frame of the login and registration pages. */
function LoginLayout() {
  return (
    <main className="login">
      <p className="brand">SubTrack</p>
      <p>Manage your recurring subscriptions in one place.</p>
      <div className="card">
        <Outlet />
      </div>
    </main>
  )
}

export default LoginLayout
