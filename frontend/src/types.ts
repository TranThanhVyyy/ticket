export type UserRole = 'customer' | 'agent' | 'manager'

export type TicketStatus = 'new' | 'in_progress' | 'resolved' | 'closed'

export type TicketPriority = 1 | 2 | 3

export interface User {
  id: string
  username: string
  role: UserRole
}

export interface Category {
  id: string
  name: string
}

export interface TicketComment {
  id: string
  content: string
  author: User
  created_at: string
}

export interface TicketAttachment {
  id: string
  name: string
  url: string
  created_at: string
}

export interface Ticket {
  id: string
  title: string
  description: string
  status: TicketStatus
  priority: TicketPriority
  category: Category | null
  created_by: User
  assignee: User | null
  created_at: string
  updated_at: string
  comments: TicketComment[]
  attachments: TicketAttachment[]
}

export interface Page<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface DashboardSummary {
  totals: {
    total: number
    new: number
    in_progress: number
    resolved: number
    closed: number
  }
  assignees: Array<{ username: string; total: number }>
}

export interface TicketExportJob {
  id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  status_url?: string
  download_url: string | null
  error?: string | null
}
