import { Navigate, Route, Routes } from 'react-router'
import HealthMessage from './components/HealthMessage.tsx'
import Layout from './components/Layout.tsx'
import LoginGuard from './components/LoginGuard.tsx'
import LoginLayout from './components/LoginLayout.tsx'
import CategoriesPage from './pages/CategoriesPage.tsx'
import DashboardPage from './pages/DashboardPage.tsx'
import EditSubscriptionPage from './pages/EditSubscriptionPage.tsx'
import LoginPage from './pages/LoginPage.tsx'
import NewSubscriptionPage from './pages/NewSubscriptionPage.tsx'
import RegisterPage from './pages/RegisterPage.tsx'
import RenewalsPage from './pages/RenewalsPage.tsx'
import SubscriptionPage from './pages/SubscriptionPage.tsx'
import SubscriptionsPage from './pages/SubscriptionsPage.tsx'

function App() {
  return (
    <>
      <HealthMessage />
      <Routes>
        <Route element={<LoginGuard loggedIn={true} />}>
          <Route element={<Layout />}>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/subscriptions" element={<SubscriptionsPage />} />
            <Route path="/subscriptions/new" element={<NewSubscriptionPage />} />
            <Route path="/subscriptions/:id" element={<SubscriptionPage />} />
            <Route path="/subscriptions/:id/edit" element={<EditSubscriptionPage />} />
            <Route path="/renewals" element={<RenewalsPage />} />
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
