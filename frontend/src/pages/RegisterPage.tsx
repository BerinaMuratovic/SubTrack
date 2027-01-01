import { Link } from 'react-router'
import { register } from '../api/auth.ts'
import AccountForm from '../components/AccountForm.tsx'

function RegisterPage() {
  return (
    <>
      <h1>Register</h1>
      <AccountForm
        buttonText="Create account"
        passwordType="new-password"
        passwordHint="15 to 128 characters. Spaces are allowed, so a sentence works well."
        send={register}
      />
      <p>
        Already have an account? <Link to="/login">Log in</Link>
      </p>
    </>
  )
}

export default RegisterPage
