export class ApiError extends Error {
  readonly status: number

  constructor(
    message: string,
    status: number,
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function csrfCookie(): string | null {
  const cookie = document.cookie
    .split('; ')
    .find((part) => part.startsWith('csrftoken='))
  return cookie ? decodeURIComponent(cookie.slice('csrftoken='.length)) : null
}

async function ensureCsrfCookie(): Promise<void> {
  const response = await fetch('/api/auth/csrf/', {
    credentials: 'same-origin',
  })
  if (!response.ok) {
    throw new ApiError('Không thể khởi tạo phiên bảo mật.', response.status)
  }
}

export async function apiRequest<T>(
  path: string,
  options: {
    method?: string
    body?: unknown
  } = {},
): Promise<T> {
  const method = options.method ?? 'GET'
  const headers = new Headers()
  let body: BodyInit | undefined

  if (options.body instanceof FormData) {
    body = options.body
  } else if (options.body !== undefined) {
    headers.set('Content-Type', 'application/json')
    body = JSON.stringify(options.body)
  }

  if (!['GET', 'HEAD', 'OPTIONS'].includes(method.toUpperCase())) {
    if (!csrfCookie()) {
      await ensureCsrfCookie()
    }
    const token = csrfCookie()
    if (!token) {
      throw new ApiError('Không nhận được mã CSRF từ máy chủ.', 0)
    }
    headers.set('X-CSRFToken', token)
  }

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body,
    credentials: 'same-origin',
  })

  if (!response.ok) {
    let message = `Yêu cầu thất bại (${response.status}).`
    try {
      const data: unknown = await response.json()
      if (typeof data === 'object' && data !== null) {
        const detail = Reflect.get(data, 'detail')
        if (typeof detail === 'string') {
          message = detail
        } else {
          const firstError = Object.values(data).flatMap((value) =>
            Array.isArray(value) ? value : [],
          )[0]
          if (typeof firstError === 'string') {
            message = firstError
          }
        }
      }
    } catch {
      message = `Yêu cầu thất bại (${response.status}).`
    }
    throw new ApiError(message, response.status)
  }

  if (response.status === 204) {
    return undefined as T
  }
  return (await response.json()) as T
}

export function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : 'Đã xảy ra lỗi không xác định.'
}
