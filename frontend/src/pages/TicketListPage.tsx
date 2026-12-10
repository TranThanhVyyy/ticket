import { useEffect, useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

import { apiRequest, errorMessage } from '../api'
import { PageHeader } from '../components/PageHeader'
import { PriorityBadge, StatusBadge } from '../components/StatusBadge'
import type { Page, Ticket } from '../types'

const pageSize = 20

function formatDate(value: string): string {
  return new Intl.DateTimeFormat('vi-VN', { dateStyle: 'medium' }).format(
    new Date(value),
  )
}

export function TicketListPage() {
  const location = useLocation()
  const navigate = useNavigate()
  const query = new URLSearchParams(location.search)
  const [tickets, setTickets] = useState<Page<Ticket> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [loadedSearch, setLoadedSearch] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    const currentSearch = location.search
    apiRequest<Page<Ticket>>(`/tickets/${location.search}`)
      .then((response) => {
        if (!active) return
        setTickets(response)
        setError('')
        setLoadedSearch(currentSearch)
      })
      .catch((requestError: unknown) => {
        if (!active) return
        setError(errorMessage(requestError))
        setLoadedSearch(currentSearch)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [location.search])

  function applyFilters(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const formData = new FormData(event.currentTarget)
    const params = new URLSearchParams()
    const search = String(formData.get('q') ?? '').trim()
    const status = String(formData.get('status') ?? '')
    const priority = String(formData.get('priority') ?? '')
    if (search.trim()) params.set('q', search.trim())
    if (status) params.set('status', status)
    if (priority) params.set('priority', priority)
    navigate({ pathname: '/tickets', search: params.toString() })
  }

  function goToPage(page: number) {
    const params = new URLSearchParams(location.search)
    params.set('page', String(page))
    navigate({ pathname: '/tickets', search: params.toString() })
  }

  const pageNumber = Number(query.get('page') ?? '1')
  const pageCount = Math.max(1, Math.ceil((tickets?.count ?? 0) / pageSize))
  const isLoading = loading || loadedSearch !== location.search

  return (
    <>
      <PageHeader
        eyebrow="Không gian hỗ trợ"
        title="Ticket"
        description="Theo dõi và xử lý các yêu cầu hỗ trợ của bạn."
        action={
          <Link className="button button-primary" to="/tickets/new">
            <span aria-hidden="true">＋</span> Tạo ticket
          </Link>
        }
      />

      <form
        className="filters"
        key={location.search}
        onSubmit={applyFilters}
        role="search"
      >
        <label className="visually-hidden" htmlFor="ticket-search">
          Tìm ticket
        </label>
        <input
          id="ticket-search"
          defaultValue={query.get('q') ?? ''}
          name="q"
          placeholder="Tìm theo tiêu đề, mô tả hoặc danh mục"
          type="search"
        />
        <label className="visually-hidden" htmlFor="ticket-status">
          Lọc theo trạng thái
        </label>
        <select
          id="ticket-status"
          defaultValue={query.get('status') ?? ''}
          name="status"
        >
          <option value="">Tất cả trạng thái</option>
          <option value="new">Mới</option>
          <option value="in_progress">Đang xử lý</option>
          <option value="resolved">Đã xử lý</option>
          <option value="closed">Đã đóng</option>
        </select>
        <label className="visually-hidden" htmlFor="ticket-priority">
          Lọc theo mức ưu tiên
        </label>
        <select
          id="ticket-priority"
          defaultValue={query.get('priority') ?? ''}
          name="priority"
        >
          <option value="">Tất cả mức ưu tiên</option>
          <option value="1">Thấp</option>
          <option value="2">Trung bình</option>
          <option value="3">Cao</option>
        </select>
        <button className="button button-primary" type="submit">
          Lọc
        </button>
      </form>

      {error && loadedSearch === location.search && (
        <p className="notice notice-error">{error}</p>
      )}
      <section className="panel table-card" aria-label="Danh sách ticket">
        {isLoading ? (
          <p className="loading-state">Đang tải danh sách ticket…</p>
        ) : tickets?.results.length ? (
          <>
            <div className="table-scroll">
              <table className="ticket-table">
                <thead>
                  <tr>
                    <th>Ticket</th>
                    <th>Trạng thái</th>
                    <th>Ưu tiên</th>
                    <th>Người yêu cầu</th>
                    <th>Phụ trách</th>
                    <th>Ngày tạo</th>
                    <th aria-label="Thao tác" />
                  </tr>
                </thead>
                <tbody>
                  {tickets.results.map((ticket) => (
                    <tr key={ticket.id}>
                      <td>
                        <Link className="ticket-title" to={`/tickets/${ticket.id}`}>
                          {ticket.title}
                        </Link>
                        <span className="ticket-id">#{ticket.id.slice(0, 12)}</span>
                      </td>
                      <td>
                        <StatusBadge status={ticket.status} />
                      </td>
                      <td>
                        <PriorityBadge priority={ticket.priority} />
                      </td>
                      <td>{ticket.created_by.username}</td>
                      <td>{ticket.assignee?.username ?? 'Chưa gán'}</td>
                      <td>{formatDate(ticket.created_at)}</td>
                      <td>
                        <Link className="button button-sm" to={`/tickets/${ticket.id}`}>
                          Mở
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <footer className="table-footer">
              <span>{tickets.count} ticket</span>
              <div className="pagination">
                <span>
                  Trang {pageNumber} / {pageCount}
                </span>
                <div className="pagination-actions">
                  <button
                    className="button button-sm"
                    disabled={pageNumber <= 1}
                    onClick={() => goToPage(pageNumber - 1)}
                    type="button"
                  >
                    Trước
                  </button>
                  <button
                    className="button button-sm"
                    disabled={pageNumber >= pageCount}
                    onClick={() => goToPage(pageNumber + 1)}
                    type="button"
                  >
                    Sau
                  </button>
                </div>
              </div>
            </footer>
          </>
        ) : (
          <div className="empty-state">
            <h2>Chưa có ticket phù hợp</h2>
            <p>Thử đổi điều kiện lọc hoặc tạo một ticket mới.</p>
            <Link className="button button-primary" to="/tickets/new">
              Tạo ticket
            </Link>
          </div>
        )}
      </section>
    </>
  )
}
