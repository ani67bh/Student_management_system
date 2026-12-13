import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { vi } from 'vitest'
import Register from '../pages/Register'
import api from '../services/api'

vi.mock('../services/api', () => ({
  default: { post: vi.fn() },
}))

const mockedApi = vi.mocked(api)

beforeEach(() => vi.clearAllMocks())

function renderRegister() {
  render(
    <MemoryRouter>
      <Register />
    </MemoryRouter>
  )
}

test('renders all registration fields', () => {
  renderRegister()
  expect(screen.getByLabelText(/full name/i)).toBeInTheDocument()
  expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
  expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
  expect(screen.getByLabelText(/date of birth/i)).toBeInTheDocument()
  expect(screen.getByLabelText(/contact number/i)).toBeInTheDocument()
})

test('calls POST /auth/register with form data on submit', async () => {
  mockedApi.post.mockResolvedValueOnce({ data: { id: 1, role: 'patient' } })
  renderRegister()
  fireEvent.change(screen.getByLabelText(/full name/i), { target: { value: 'Alice' } })
  fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'alice@test.com' } })
  fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'alicepass' } })
  fireEvent.change(screen.getByLabelText(/date of birth/i), { target: { value: '1992-03-10' } })
  fireEvent.change(screen.getByLabelText(/contact number/i), { target: { value: '9876543210' } })
  fireEvent.click(screen.getByRole('button', { name: /create account/i }))
  await waitFor(() => {
    expect(mockedApi.post).toHaveBeenCalledWith('/auth/register', expect.objectContaining({
      full_name: 'Alice',
      email: 'alice@test.com',
    }))
  })
})

test('shows error message when registration fails', async () => {
  mockedApi.post.mockRejectedValueOnce({
    response: { data: { detail: 'Email already registered.' } },
  })
  renderRegister()
  fireEvent.change(screen.getByLabelText(/full name/i), { target: { value: 'Alice' } })
  fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'dup@test.com' } })
  fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'alicepass' } })
  fireEvent.change(screen.getByLabelText(/date of birth/i), { target: { value: '1992-03-10' } })
  fireEvent.change(screen.getByLabelText(/contact number/i), { target: { value: '9876543210' } })
  fireEvent.click(screen.getByRole('button', { name: /create account/i }))
  await waitFor(() => {
    expect(screen.getByText('Email already registered.')).toBeInTheDocument()
  })
})

test('shows sign-in link', () => {
  renderRegister()
  expect(screen.getByRole('link', { name: /sign in/i })).toBeInTheDocument()
})
