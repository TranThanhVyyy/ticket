import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { apiRequest, errorMessage } from '../api'
import { useAuth } from '../useAuth'
import { PageHeader } from '../components/PageHeader'
import type { Category, Ticket, TicketStatus, User } from '../types'

export function TicketFormPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const editing = Boolean(id)
  const [categories, setCategories] = useState<Category[]>([])
  const [agents, setAgents] = useState<User[]>([])
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [priority, setPriority] = useState('2')
  const [status, setStatus] = useState<TicketStatus>('new')
  const [assigneeId, setAssigneeId] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    async function loadForm() {
      setLoading(true)
      setError('')
      try {
        const categoryList = await apiRequest<Category[]>('/categories/')
        const currentTicket = editing
          ? await apiRequest<Ticket>(`/tickets/${id}/`)
          : null
        const agentList =
          editing && user?.role !== 'customer'
            ? await apiRequest<User[]>('/agents/')
            : []
        if (!active) return
        setCategories(categoryList)
        setAgents(agentList)
        if (currentTicket) {
          setTicket(currentTicket)
          setTitle(currentTicket.title)
          setDescription(currentTicket.description)
          setCategoryId(currentTicket.category?.id ?? '')
          setPriority(String(currentTicket.priority))
          setStatus(currentTicket.status)
          setAssigneeId(currentTicket.assignee?.id ?? '')
        }
      } catch (requestError) {
        if (active) setError(errorMessage(requestError))
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadForm()
    return () => {
      active = false
    }
  }, [editing, id, user?.role])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSaving(true)
    setError('')
    const payload: Record<string, string | number | null> = {
      title,
      description,
      category_id: categoryId || null,
      priority: Number(priority),
    }
    if (editing && user?.role !== 'customer') {
      payload.status = status
      payload.assignee_id = assigneeId || null
    }
    try {
      const saved = await apiRequest<Ticket>(
        editing ? `/tickets/${id}/` : '/tickets/',
        {
          method: editing ? 'PATCH' : 'POST',
          body: payload,
        },
      )
      navigate(editing ? `/tickets/${saved.id}` : '/tickets', { replace: true })
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <p className="loading-state">Đang tải biểu mẫu…</p>
  if (error && !ticket && editing) return <p className="notice notice-error">{error}</p>

  const customerCannotEditClosed =
    user?.role === 'customer' && ticket?.status === 'closed'

  return (
    <>
      <PageHeader
        eyebrow={editing ? 'Cập nhật yêu cầu hỗ trợ' : 'Yêu cầu hỗ trợ'}
        title={editing ? 'Chỉnh sửa ticket' : 'Tạo ticket'}
        description={
          editing
            ? 'Cập nhật nội dung và thông tin xử lý ticket.'
            : 'Mô tả vấn đề để đội hỗ trợ có thể giúp bạn.'
        }
      />
      {error && <p className="notice notice-error">{error}</p>}
      {customerCannotEditClosed && (
        <p className="notice notice-error">Ticket đã đóng, không thể chỉnh sửa.</p>
      )}
      <form className="panel form-card form-fields" onSubmit={submit}>
        <div>
          <label htmlFor="title">Tiêu đề</label>
          <input
            id="title"
            maxLength={200}
            onChange={(event) => setTitle(event.target.value)}
            required
            value={title}
          />
        </div>
        <div>
          <label htmlFor="description">Mô tả</label>
          <textarea
            id="description"
            onChange={(event) => setDescription(event.target.value)}
            required
            rows={5}
            value={description}
          />
        </div>
        <div className="form-row">
          <div>
            <label htmlFor="category">Danh mục</label>
            <select
              id="category"
              onChange={(event) => setCategoryId(event.target.value)}
              value={categoryId}
            >
              <option value="">Chưa phân loại</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="priority">Mức ưu tiên</label>
            <select
              id="priority"
              onChange={(event) => setPriority(event.target.value)}
              value={priority}
            >
              <option value="1">Thấp</option>
              <option value="2">Trung bình</option>
              <option value="3">Cao</option>
            </select>
          </div>
        </div>
        {editing && user?.role !== 'customer' && (
          <div className="form-row">
            <div>
              <label htmlFor="status">Trạng thái</label>
              <select
                id="status"
                onChange={(event) => setStatus(event.target.value as TicketStatus)}
                value={status}
              >
                <option value="new">Mới</option>
                <option value="in_progress">Đang xử lý</option>
                <option value="resolved">Đã xử lý</option>
                <option value="closed">Đã đóng</option>
              </select>
            </div>
            <div>
              <label htmlFor="assignee-edit">Người phụ trách</label>
              <select
                id="assignee-edit"
                onChange={(event) => setAssigneeId(event.target.value)}
                value={assigneeId}
              >
                <option value="">Chưa gán</option>
                {agents.map((agent) => (
                  <option key={agent.id} value={agent.id}>
                    {agent.username}
                  </option>
                ))}
              </select>
            </div>
          </div>
        )}
        <div className="form-actions">
          <button
            className="button button-primary"
            disabled={saving || customerCannotEditClosed}
            type="submit"
          >
            {saving ? 'Đang lưu…' : 'Lưu ticket'}
          </button>
          <Link className="button" to={editing && id ? `/tickets/${id}` : '/tickets'}>
            Hủy
          </Link>
        </div>
      </form>
    </>
  )
}
