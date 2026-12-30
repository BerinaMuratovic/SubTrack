import { Link } from 'react-router'
import { logIn } from '../api/auth.ts'
import AccountForm from '../components/AccountForm.tsx'

function LoginPage() {
  return (
    <>
      <h2>Log in</h2>
      <AccountForm buttonText="Log in" passwordType="current-password" send={logIn} />
      <p>
        No account yet? <Link to="/register">Register</Link>
      </p>
    </>
  )
}

export default LoginPage
