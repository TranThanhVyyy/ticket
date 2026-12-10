import type { TicketPriority, TicketStatus } from '../types'

const statuses: Record<TicketStatus, string> = {
  new: 'Mới',
  in_progress: 'Đang xử lý',
  resolved: 'Đã xử lý',
  closed: 'Đã đóng',
}

const priorities: Record<TicketPriority, string> = {
  1: 'Thấp',
  2: 'Trung bình',
  3: 'Cao',
}

export function StatusBadge({ status }: { status: TicketStatus }) {
  return <span className={`badge status-${status}`}>{statuses[status]}</span>
}

export function PriorityBadge({ priority }: { priority: TicketPriority }) {
  return <span className={`badge priority-${priority}`}>Ưu tiên {priorities[priority]}</span>
}

