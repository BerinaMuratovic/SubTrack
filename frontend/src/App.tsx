import { Navigate, Route, Routes } from 'react-router'
import HealthMessage from './components/HealthMessage.tsx'
import LoginGuard from './components/LoginGuard.tsx'
import LoginPage from './pages/LoginPage.tsx'
import RegisterPage from './pages/RegisterPage.tsx'
import StartPage from './pages/StartPage.tsx'

function App() {
  return (
    <main>
      <h1>SubTrack</h1>
      <p>Manage your recurring subscriptions in one place.</p>
      <HealthMessage />
      <Routes>
        <Route element={<LoginGuard loggedIn={true} />}>
          <Route path="/" element={<StartPage />} />
        </Route>
        <Route element={<LoginGuard loggedIn={false} />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </main>
  )
}

export default App
