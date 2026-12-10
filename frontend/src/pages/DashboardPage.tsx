import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { apiRequest, errorMessage } from '../api'
import { PageHeader } from '../components/PageHeader'
import type { DashboardSummary, TicketExportJob } from '../types'

const cards = [
  { key: 'total', label: 'Tổng ticket' },
  { key: 'new', label: 'Mới' },
  { key: 'in_progress', label: 'Đang xử lý' },
  { key: 'resolved', label: 'Đã xử lý' },
  { key: 'closed', label: 'Đã đóng' },
] as const

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [exportJob, setExportJob] = useState<TicketExportJob | null>(null)
  const [exporting, setExporting] = useState(false)
  const [exportError, setExportError] = useState('')

  useEffect(() => {
    apiRequest<DashboardSummary>('/dashboard/')
      .then(setSummary)
      .catch((requestError: unknown) => setError(errorMessage(requestError)))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (!exportJob || ['completed', 'failed'].includes(exportJob.status)) {
      return
    }

    const timer = window.setTimeout(() => {
      apiRequest<TicketExportJob>(`/exports/tickets/${exportJob.id}/`)
        .then(setExportJob)
        .catch((requestError: unknown) => setExportError(errorMessage(requestError)))
    }, 1500)
    return () => window.clearTimeout(timer)
  }, [exportJob])

  async function startExport() {
    setExporting(true)
    setExportError('')
    try {
      const job = await apiRequest<TicketExportJob>('/exports/tickets/', {
        method: 'POST',
      })
      setExportJob(job)
    } catch (requestError) {
      setExportError(errorMessage(requestError))
    } finally {
      setExporting(false)
    }
  }

  const exportPending = exportJob
    ? ['pending', 'running'].includes(exportJob.status)
    : false

  return (
    <>
      <PageHeader
        eyebrow="Hoạt động hỗ trợ"
        title="Tổng quan"
        description="Tình hình tiếp nhận và xử lý ticket."
        action={(
          <div className="dashboard-actions">
            <button
              className="button button-primary"
              type="button"
              disabled={exporting || exportPending}
              onClick={startExport}
            >
              {exporting || exportPending ? 'Đang chuẩn bị Excel…' : 'Xuất Excel'}
            </button>
            <Link className="button" to="/tickets">
              Xem danh sách ticket
            </Link>
          </div>
        )}
      />
      {error && <p className="notice notice-error">{error}</p>}
      {exportError && <p className="notice notice-error">{exportError}</p>}
      {exportJob?.status === 'failed' && (
        <p className="notice notice-error">
          {exportJob.error || 'Không thể tạo tệp Excel. Vui lòng thử lại sau.'}
        </p>
      )}
      {exportJob?.status === 'completed' && exportJob.download_url && (
        <p className="notice notice-success">
          Tệp Excel đã sẵn sàng.{' '}
          <a href={exportJob.download_url}>Tải xuống</a>
        </p>
      )}
      {loading ? (
        <p className="loading-state">Đang tải thống kê…</p>
      ) : summary ? (
        <>
          <section className="kpi-grid" aria-label="Thống kê ticket">
            {cards.map(({ key, label }) => (
              <article className="kpi-card" key={key}>
                <p className="kpi-label">{label}</p>
                <p className="kpi-value">{summary.totals[key]}</p>
              </article>
            ))}
          </section>
          <section className="panel">
            <div className="panel-heading">
              <h2>Ticket theo nhân viên phụ trách</h2>
              <p className="muted">Số lượng ticket đang được giao cho từng người.</p>
            </div>
            {summary.assignees.length ? (
              <div className="table-scroll">
                <table className="table dashboard-table">
                  <thead>
                    <tr>
                      <th>Nhân viên</th>
                      <th>Số ticket</th>
                    </tr>
                  </thead>
                  <tbody>
                    {summary.assignees.map((assignee) => (
                      <tr key={assignee.username}>
                        <td>{assignee.username}</td>
                        <td>{assignee.total}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="empty-state">Chưa có ticket được phân công.</p>
            )}
          </section>
        </>
      ) : null}
    </>
  )
}
