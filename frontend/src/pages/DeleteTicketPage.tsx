import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { apiRequest, errorMessage } from '../api'
import { PageHeader } from '../components/PageHeader'
import type { Ticket } from '../types'

export function DeleteTicketPage() {
  const { id = '' } = useParams()
  const navigate = useNavigate()
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [loading, setLoading] = useState(true)
  const [deleting, setDeleting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    apiRequest<Ticket>(`/tickets/${id}/`)
      .then(setTicket)
      .catch((requestError: unknown) => setError(errorMessage(requestError)))
      .finally(() => setLoading(false))
  }, [id])

  async function confirmDelete() {
    setDeleting(true)
    setError('')
    try {
      await apiRequest<void>(`/tickets/${id}/`, { method: 'DELETE' })
      navigate('/tickets', { replace: true })
    } catch (requestError) {
      setError(errorMessage(requestError))
      setDeleting(false)
    }
  }

  if (loading) return <p className="loading-state">Đang tải ticket…</p>
  if (!ticket) return <p className="notice notice-error">{error || 'Không tìm thấy ticket.'}</p>

  return (
    <>
      <PageHeader eyebrow="Quản lý ticket" title="Xác nhận xóa" />
      <section className="panel confirm-card">
        <p>Bạn có chắc chắn muốn xóa ticket này không? Thao tác này không thể hoàn tác.</p>
        <div className="confirm-summary">{ticket.title}</div>
        {error && <p className="notice notice-error">{error}</p>}
        <div className="form-actions">
          <button
            className="button button-danger"
            disabled={deleting}
            onClick={() => void confirmDelete()}
            type="button"
          >
            {deleting ? 'Đang xóa…' : 'Xóa ticket'}
          </button>
          <Link className="button" to={`/tickets/${ticket.id}`}>
            Hủy
          </Link>
        </div>
      </section>
    </>
  )
}
