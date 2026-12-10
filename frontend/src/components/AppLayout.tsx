import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'

import { useAuth } from '../useAuth'

const roleLabels = {
  customer: 'Khách hàng',
  agent: 'Nhân viên hỗ trợ',
  manager: 'Quản lý',
}

export function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [error, setError] = useState('')

  async function handleLogout() {
    setError('')
    try {
      await logout()
      navigate('/login', { replace: true })
    } catch (logoutError) {
      setError(logoutError instanceof Error ? logoutError.message : 'Không thể đăng xuất.')
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <NavLink className="brand" to="/tickets">
          <span className="brand-mark">T</span>
          <span>TicketDesk</span>
        </NavLink>
        <nav className="primary-nav" aria-label="Điều hướng chính">
          {user?.role === 'manager' && (
            <NavLink className="nav-link" to="/dashboard">
              <span aria-hidden="true">◫</span>
              Tổng quan
            </NavLink>
          )}
          <NavLink className="nav-link" to="/tickets">
            <span aria-hidden="true">▤</span>
            Ticket
          </NavLink>
        </nav>
        <div className="sidebar-account">
          <span className="avatar">{user?.username.slice(0, 1).toUpperCase()}</span>
          <span className="account-copy">
            <strong>{user?.username}</strong>
            <span>{user ? roleLabels[user.role] : ''}</span>
          </span>
          <button className="button button-quiet button-sm" onClick={handleLogout} type="button">
            Đăng xuất
          </button>
        </div>
      </aside>
      <main className="app-main">
        <div className="content-wrap">
          {error && <p className="notice notice-error">{error}</p>}
          <Outlet />
        </div>
      </main>
    </div>
  )
}
