import { render, screen, act } from '@testing-library/react'
import { AuthProvider, useAuth } from '../context/AuthContext'

function DisplayAuth() {
  const { token, role, fullName } = useAuth()
  return (
    <div>
      <span data-testid="token">{token ?? 'none'}</span>
      <span data-testid="role">{role ?? 'none'}</span>
      <span data-testid="name">{fullName ?? 'none'}</span>
    </div>
  )
}

function LoginButton() {
  const { login, logout } = useAuth()
  return (
    <>
      <button onClick={() => login('tok123', 'doctor', 1, 'Dr. Test')}>Login</button>
      <button onClick={logout}>Logout</button>
    </>
  )
}

function TestApp() {
  return (
    <AuthProvider>
      <DisplayAuth />
      <LoginButton />
    </AuthProvider>
  )
}

beforeEach(() => localStorage.clear())

test('initial state is empty when localStorage is clear', () => {
  render(<TestApp />)
  expect(screen.getByTestId('token').textContent).toBe('none')
  expect(screen.getByTestId('role').textContent).toBe('none')
})

test('login stores token and role', async () => {
  render(<TestApp />)
  await act(async () => { screen.getByText('Login').click() })
  expect(screen.getByTestId('token').textContent).toBe('tok123')
  expect(screen.getByTestId('role').textContent).toBe('doctor')
  expect(screen.getByTestId('name').textContent).toBe('Dr. Test')
})

test('login persists token to localStorage', async () => {
  render(<TestApp />)
  await act(async () => { screen.getByText('Login').click() })
  expect(localStorage.getItem('token')).toBe('tok123')
  expect(localStorage.getItem('role')).toBe('doctor')
})

test('logout clears token and role', async () => {
  render(<TestApp />)
  await act(async () => { screen.getByText('Login').click() })
  await act(async () => { screen.getByText('Logout').click() })
  expect(screen.getByTestId('token').textContent).toBe('none')
  expect(screen.getByTestId('role').textContent).toBe('none')
  expect(localStorage.getItem('token')).toBeNull()
})

test('restores auth state from localStorage on mount', () => {
  localStorage.setItem('token', 'persisted-tok')
  localStorage.setItem('role', 'staff')
  localStorage.setItem('userId', '2')
  localStorage.setItem('fullName', 'Clinic Staff')
  render(<TestApp />)
  expect(screen.getByTestId('token').textContent).toBe('persisted-tok')
  expect(screen.getByTestId('role').textContent).toBe('staff')
})
