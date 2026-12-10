import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { Link, useParams } from 'react-router-dom'

import { apiRequest, errorMessage } from '../api'
import { PageHeader } from '../components/PageHeader'
import { PriorityBadge, StatusBadge } from '../components/StatusBadge'
import type { Ticket, User } from '../types'
import { useAuth } from '../useAuth'

function formatDate(value: string): string {
  return new Intl.DateTimeFormat('vi-VN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

async function fetchTicketData(
  id: string,
  isManager: boolean,
): Promise<{ ticket: Ticket; agents: User[] }> {
  const ticket = await apiRequest<Ticket>(`/tickets/${id}/`)
  const agents = isManager ? await apiRequest<User[]>('/agents/') : []
  return { ticket, agents }
}

export function TicketDetailPage() {
  const { id = '' } = useParams()
  const { user } = useAuth()
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [agents, setAgents] = useState<User[]>([])
  const [assigneeId, setAssigneeId] = useState('')
  const [comment, setComment] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  useEffect(() => {
    let active = true
    fetchTicketData(id, user?.role === 'manager')
      .then(({ ticket: currentTicket, agents: currentAgents }) => {
        if (!active) return
        setTicket(currentTicket)
        setAssigneeId(currentTicket.assignee?.id ?? '')
        setAgents(currentAgents)
        setError('')
      })
      .catch((requestError: unknown) => {
        if (active) setError(errorMessage(requestError))
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [id, user?.role])

  const reload = useCallback(async () => {
    try {
      const { ticket: currentTicket, agents: currentAgents } =
        await fetchTicketData(id, user?.role === 'manager')
      setTicket(currentTicket)
      setAssigneeId(currentTicket.assignee?.id ?? '')
      setAgents(currentAgents)
      setError('')
    } catch (requestError) {
      setError(errorMessage(requestError))
    }
  }, [id, user])

  async function submitComment(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await apiRequest(`/tickets/${id}/comments/`, {
        method: 'POST',
        body: { content: comment },
      })
      setComment('')
      setNotice('Đã thêm bình luận.')
      await reload()
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setBusy(false)
    }
  }

  async function uploadAttachment(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!file) return
    const form = event.currentTarget
    const formData = new FormData()
    formData.set('file', file)
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await apiRequest(`/tickets/${id}/attachments/`, {
        method: 'POST',
        body: formData,
      })
      setFile(null)
      form.reset()
      setNotice('Đã tải tệp đính kèm.')
      await reload()
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setBusy(false)
    }
  }

  async function runAction(action: 'assign' | 'resolve' | 'close') {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await apiRequest(`/tickets/${id}/${action}/`, {
        method: 'POST',
        body: action === 'assign' ? { assignee_id: assigneeId } : {},
      })
      setNotice(
        action === 'assign'
          ? 'Đã gán ticket.'
          : action === 'resolve'
            ? 'Đã chuyển ticket sang Đã xử lý.'
            : 'Đã đóng ticket.',
      )
      await reload()
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setBusy(false)
    }
  }

  if (loading || (ticket?.id !== id && !error)) {
    return <p className="loading-state">Đang tải chi tiết ticket…</p>
  }
  if (error && ticket?.id !== id) return <p className="notice notice-error">{error}</p>
  if (!ticket) return null

  const canResolve = user?.role === 'agent' || user?.role === 'manager'
  const canClose =
    ticket.status === 'resolved' &&
    (ticket.created_by.id === user?.id || user?.role === 'manager')

  return (
    <>
      <p className="breadcrumb">
        <Link to="/tickets">Ticket</Link> / Chi tiết
      </p>
      <PageHeader
        eyebrow={`#${ticket.id}`}
        title={ticket.title}
        action={
          <div className="detail-actions">
            <Link className="button" to={`/tickets/${ticket.id}/edit`}>
              Chỉnh sửa
            </Link>
            {user?.role === 'manager' && (
              <Link className="button button-danger" to={`/tickets/${ticket.id}/delete`}>
                Xóa ticket
              </Link>
            )}
          </div>
        }
      />
      <div className="detail-meta">
        <StatusBadge status={ticket.status} />
        <PriorityBadge priority={ticket.priority} />
        <span>
          Gửi bởi <strong>{ticket.created_by.username}</strong>
        </span>
      </div>

      {error && <p className="notice notice-error">{error}</p>}
      {notice && <p className="notice notice-success">{notice}</p>}

      <div className="detail-grid">
        <div className="content-stack">
          <section className="panel">
            <div className="panel-heading">
              <h2>Nội dung yêu cầu</h2>
              <span className="muted">{ticket.category?.name ?? 'Chưa phân loại'}</span>
            </div>
            <p className="ticket-description">{ticket.description}</p>
          </section>

          <section className="panel">
            <div className="panel-heading">
              <h2>Trao đổi</h2>
              <span className="badge">{ticket.comments.length}</span>
            </div>
            {ticket.comments.length ? (
              <div className="conversation">
                {ticket.comments.map((item) => (
                  <article className="conversation-item" key={item.id}>
                    <div className="conversation-meta">
                      <strong>{item.author.username}</strong>
                      <time dateTime={item.created_at}>{formatDate(item.created_at)}</time>
                    </div>
                    <p>{item.content}</p>
                  </article>
                ))}
              </div>
            ) : (
              <p className="empty-inline">Chưa có trao đổi nào.</p>
            )}
            {ticket.status !== 'closed' && (
              <form className="form-section" onSubmit={submitComment}>
                <label htmlFor="comment">Nội dung</label>
                <textarea
                  id="comment"
                  onChange={(event) => setComment(event.target.value)}
                  placeholder="Nhập nội dung trao đổi…"
                  required
                  rows={3}
                  value={comment}
                />
                <button className="button button-primary" disabled={busy} type="submit">
                  Gửi bình luận
                </button>
              </form>
            )}
          </section>

          <section className="panel">
            <div className="panel-heading">
              <h2>Tệp đính kèm</h2>
            </div>
            {ticket.attachments.length ? (
              <ul className="file-list">
                {ticket.attachments.map((attachment) => (
                  <li key={attachment.id}>
                    <a href={attachment.url} rel="noreferrer" target="_blank">
                      {attachment.name.split('/').pop()}
                    </a>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="empty-inline">Chưa có tệp đính kèm.</p>
            )}
            {ticket.status !== 'closed' && (
              <form className="form-section upload-form" onSubmit={uploadAttachment}>
                <label htmlFor="attachment">Thêm tệp (tối đa 5 MB)</label>
                <input
                  accept=".jpg,.jpeg,.png,.gif,.pdf,.doc,.docx,.txt,.xlsx"
                  id="attachment"
                  onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                  type="file"
                />
                <button className="button" disabled={busy || !file} type="submit">
                  Tải tệp lên
                </button>
              </form>
            )}
          </section>
        </div>

        <aside className="panel">
          <div className="panel-heading">
            <h2>Thông tin xử lý</h2>
          </div>
          <dl className="property-list">
            <div>
              <dt>Trạng thái</dt>
              <dd><StatusBadge status={ticket.status} /></dd>
            </div>
            <div>
              <dt>Mức ưu tiên</dt>
              <dd><PriorityBadge priority={ticket.priority} /></dd>
            </div>
            <div>
              <dt>Người yêu cầu</dt>
              <dd>{ticket.created_by.username}</dd>
            </div>
            <div>
              <dt>Người phụ trách</dt>
              <dd>{ticket.assignee?.username ?? 'Chưa gán'}</dd>
            </div>
            <div>
              <dt>Ngày tạo</dt>
              <dd>{formatDate(ticket.created_at)}</dd>
            </div>
            <div>
              <dt>Cập nhật</dt>
              <dd>{formatDate(ticket.updated_at)}</dd>
            </div>
          </dl>

          {user?.role === 'manager' && ticket.status !== 'closed' && (
            <div className="action-stack">
              <label htmlFor="assignee">Gán cho nhân viên</label>
              <select
                id="assignee"
                onChange={(event) => setAssigneeId(event.target.value)}
                value={assigneeId}
              >
                <option value="">Chọn nhân viên</option>
                {agents.map((agent) => (
                  <option key={agent.id} value={agent.id}>
                    {agent.username}
                  </option>
                ))}
              </select>
              <button
                className="button button-primary"
                disabled={busy || !assigneeId}
                onClick={() => void runAction('assign')}
                type="button"
              >
                Gán ticket
              </button>
            </div>
          )}
          {canResolve && ticket.status !== 'resolved' && ticket.status !== 'closed' && (
            <button
              className="button button-primary action-button"
              disabled={busy}
              onClick={() => void runAction('resolve')}
              type="button"
            >
              Đánh dấu đã xử lý
            </button>
          )}
          {canClose && (
            <button
              className="button button-danger action-button"
              disabled={busy}
              onClick={() => void runAction('close')}
              type="button"
            >
              Đóng ticket
            </button>
          )}
        </aside>
      </div>
    </>
  )
}
