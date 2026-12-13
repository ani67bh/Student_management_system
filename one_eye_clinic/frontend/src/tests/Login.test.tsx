import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { vi } from 'vitest'
import Login from '../pages/Login'
import { AuthProvider } from '../context/AuthContext'
import api from '../services/api'

vi.mock('../services/api', () => ({
  default: { post: vi.fn() },
}))

const mockedApi = vi.mocked(api)

beforeEach(() => {
  localStorage.clear()
  vi.clearAllMocks()
})

function renderLogin() {
  render(
    <AuthProvider>
      <MemoryRouter>
        <Login />
      </MemoryRouter>
    </AuthProvider>
  )
}

test('renders email, password fields and sign-in button', () => {
  renderLogin()
  expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
  expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument()
})

test('shows error message on invalid credentials', async () => {
  mockedApi.post.mockRejectedValueOnce({
    response: { data: { detail: 'Invalid credentials.' } },
  })
  renderLogin()
  fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'bad@test.com' } })
  fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'wrongpass' } })
  fireEvent.click(screen.getByRole('button', { name: /sign in/i }))
  await waitFor(() => {
    expect(screen.getByText('Invalid credentials.')).toBeInTheDocument()
  })
})

test('stores token in localStorage on successful login', async () => {
  mockedApi.post.mockResolvedValueOnce({
    data: { access_token: 'jwt123', role: 'staff', user_id: 1, full_name: 'Staff User' },
  })
  renderLogin()
  fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'staff@test.com' } })
  fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'staffpass' } })
  fireEvent.click(screen.getByRole('button', { name: /sign in/i }))
  await waitFor(() => {
    expect(localStorage.getItem('token')).toBe('jwt123')
    expect(localStorage.getItem('role')).toBe('staff')
  })
})

test('button shows loading state while submitting', async () => {
  mockedApi.post.mockImplementation(() => new Promise(() => {}))
  renderLogin()
  fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'x@test.com' } })
  fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'password1' } })
  fireEvent.click(screen.getByRole('button', { name: /sign in/i }))
  await waitFor(() => {
    expect(screen.getByRole('button', { name: /signing in/i })).toBeDisabled()
  })
})

test('shows register link', () => {
  renderLogin()
  expect(screen.getByRole('link', { name: /register here/i })).toBeInTheDocument()
})
