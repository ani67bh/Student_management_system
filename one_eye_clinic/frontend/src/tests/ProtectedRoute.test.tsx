import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import ProtectedRoute from '../components/ProtectedRoute'
import { AuthProvider } from '../context/AuthContext'

beforeEach(() => localStorage.clear())

function setup(localStorageRole?: string, requiredRole = 'doctor') {
  if (localStorageRole) {
    localStorage.setItem('token', 'fake-token')
    localStorage.setItem('role', localStorageRole)
  }
  render(
    <AuthProvider>
      <MemoryRouter initialEntries={['/protected']}>
        <Routes>
          <Route path="/login" element={<div>Login Page</div>} />
          <Route
            path="/protected"
            element={
              <ProtectedRoute role={requiredRole}>
                <div>Protected Content</div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </MemoryRouter>
    </AuthProvider>
  )
}

test('renders children when authenticated with correct role', () => {
  setup('doctor', 'doctor')
  expect(screen.getByText('Protected Content')).toBeInTheDocument()
})

test('redirects to login when not authenticated', () => {
  setup(undefined, 'doctor')
  expect(screen.getByText('Login Page')).toBeInTheDocument()
  expect(screen.queryByText('Protected Content')).not.toBeInTheDocument()
})

test('redirects to login when authenticated but wrong role', () => {
  setup('patient', 'doctor')
  expect(screen.getByText('Login Page')).toBeInTheDocument()
  expect(screen.queryByText('Protected Content')).not.toBeInTheDocument()
})

test('allows staff role to access staff route', () => {
  setup('staff', 'staff')
  expect(screen.getByText('Protected Content')).toBeInTheDocument()
})
