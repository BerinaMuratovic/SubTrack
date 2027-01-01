import { Navigate, Route, Routes } from 'react-router'
import HealthMessage from './components/HealthMessage.tsx'
import Layout from './components/Layout.tsx'
import LoginGuard from './components/LoginGuard.tsx'
import LoginLayout from './components/LoginLayout.tsx'
import CategoriesPage from './pages/CategoriesPage.tsx'
import LoginPage from './pages/LoginPage.tsx'
import RegisterPage from './pages/RegisterPage.tsx'
import StartPage from './pages/StartPage.tsx'

function App() {
  return (
    <>
      <HealthMessage />
      <Routes>
        <Route element={<LoginGuard loggedIn={true} />}>
          <Route element={<Layout />}>
            <Route path="/" element={<StartPage />} />
            <Route path="/categories" element={<CategoriesPage />} />
          </Route>
        </Route>
        <Route element={<LoginGuard loggedIn={false} />}>
          <Route element={<LoginLayout />}>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  )
}

export default App
