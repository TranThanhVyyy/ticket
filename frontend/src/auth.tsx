import {
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'

import { ApiError, apiRequest } from './api'
import { AuthContext, type AuthContextValue } from './auth-context'
import type { User } from './types'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    apiRequest<User>('/auth/me/')
      .then((currentUser) => {
        if (active) setUser(currentUser)
      })
      .catch((requestError: unknown) => {
        if (!active) return
        if (
          requestError instanceof ApiError &&
          [401, 403].includes(requestError.status)
        ) {
          setUser(null)
        } else {
          setError(
            requestError instanceof Error
              ? requestError.message
              : 'Không thể kết nối máy chủ.',
          )
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      loading,
      error,
      async login(username, password) {
        setError(null)
        const response = await apiRequest<{ user: User }>('/auth/login/', {
          method: 'POST',
          body: { username, password },
        })
        setUser(response.user)
      },
      async logout() {
        await apiRequest<void>('/auth/logout/', { method: 'POST' })
        setUser(null)
      },
    }),
    [user, loading, error],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
