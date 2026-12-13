import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { ReactNode } from 'react'

interface Props {
  role: string
  children: ReactNode
}

export default function ProtectedRoute({ role, children }: Props) {
  const { token, role: userRole } = useAuth()
  if (!token) return <Navigate to="/login" replace />
  if (userRole !== role) return <Navigate to="/login" replace />
  return <>{children}</>
}
