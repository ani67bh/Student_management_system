import { createContext, useContext, useState, useCallback, ReactNode } from 'react'

interface AuthState {
  token: string | null
  role: string | null
  userId: number | null
  fullName: string | null
}

interface AuthContextType extends AuthState {
  login: (token: string, role: string, userId: number, fullName: string) => void
  logout: () => void
}

const AuthContext = createContext<AuthContextType | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [auth, setAuth] = useState<AuthState>(() => {
    const token = localStorage.getItem('token')
    const role = localStorage.getItem('role')
    const userId = localStorage.getItem('userId')
    const fullName = localStorage.getItem('fullName')
    return {
      token,
      role,
      userId: userId ? parseInt(userId) : null,
      fullName,
    }
  })

  const login = useCallback((token: string, role: string, userId: number, fullName: string) => {
    localStorage.setItem('token', token)
    localStorage.setItem('role', role)
    localStorage.setItem('userId', String(userId))
    localStorage.setItem('fullName', fullName)
    setAuth({ token, role, userId, fullName })
  }, [])

  const logout = useCallback(() => {
    localStorage.clear()
    setAuth({ token: null, role: null, userId: null, fullName: null })
  }, [])

  return <AuthContext.Provider value={{ ...auth, login, logout }}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthContextType {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
