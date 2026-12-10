import { BrowserRouter, Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom'

import { AppLayout } from './components/AppLayout'
import { DashboardPage } from './pages/DashboardPage'
import { DeleteTicketPage } from './pages/DeleteTicketPage'
import { LoginPage } from './pages/LoginPage'
import { TicketDetailPage } from './pages/TicketDetailPage'
import { TicketFormPage } from './pages/TicketFormPage'
import { TicketListPage } from './pages/TicketListPage'
import { useAuth } from './useAuth'

function RequireAuth() {
  const { user, loading, error } = useAuth()
  const location = useLocation()

  if (loading) {
    return <div className="screen-message">Đang kiểm tra phiên đăng nhập…</div>
  }
  if (error) {
    return <div className="screen-message error-message">{error}</div>
  }
  if (!user) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }
  return <Outlet />
}

function ManagerOnly() {
  const { user } = useAuth()
  return user?.role === 'manager' ? <Outlet /> : <Navigate to="/tickets" replace />
}

function PublicLogin() {
  const { user, loading } = useAuth()
  if (loading) return <div className="screen-message">Đang tải…</div>
  return user ? <Navigate to="/tickets" replace /> : <LoginPage />
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<PublicLogin />} />
        <Route element={<RequireAuth />}>
          <Route element={<AppLayout />}>
            <Route index element={<Navigate to="/tickets" replace />} />
            <Route path="/tickets" element={<TicketListPage />} />
            <Route path="/tickets/new" element={<TicketFormPage />} />
            <Route path="/tickets/:id" element={<TicketDetailPage />} />
            <Route path="/tickets/:id/edit" element={<TicketFormPage />} />
            <Route element={<ManagerOnly />}>
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/tickets/:id/delete" element={<DeleteTicketPage />} />
            </Route>
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/tickets" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
