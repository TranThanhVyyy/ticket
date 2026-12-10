import { useState, type FormEvent } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'

import { useAuth } from '../useAuth'

export function LoginPage() {
  const { login, error: authError } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const from = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await login(username, password)
      navigate(from ?? '/tickets', { replace: true })
    } catch (loginError) {
      setError(loginError instanceof Error ? loginError.message : 'Không thể đăng nhập.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="login-page">
      <section className="login-card">
        <div className="brand login-brand">
          <span className="brand-mark">T</span>
          <span>TicketDesk</span>
        </div>
        <p className="eyebrow">Không gian hỗ trợ</p>
        <h1>Đăng nhập</h1>
        <p className="page-description">Đăng nhập để xem và xử lý ticket của bạn.</p>
        {(error || authError) && <p className="notice notice-error">{error || authError}</p>}
        <form className="form-fields" onSubmit={handleSubmit}>
          <div>
            <label htmlFor="username">Tên đăng nhập</label>
            <input
              autoComplete="username"
              id="username"
              name="username"
              onChange={(event) => setUsername(event.target.value)}
              required
              value={username}
            />
          </div>
          <div>
            <label htmlFor="password">Mật khẩu</label>
            <input
              autoComplete="current-password"
              id="password"
              name="password"
              onChange={(event) => setPassword(event.target.value)}
              required
              type="password"
              value={password}
            />
          </div>
          <button className="button button-primary button-full" disabled={submitting} type="submit">
            {submitting ? 'Đang đăng nhập…' : 'Đăng nhập'}
          </button>
        </form>
      </section>
    </main>
  )
}
