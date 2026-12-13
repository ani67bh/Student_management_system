import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { vi } from 'vitest'
import AppointmentCard from '../components/AppointmentCard'
import api from '../services/api'

vi.mock('../services/api', () => ({
  default: { put: vi.fn() },
}))

const mockedApi = vi.mocked(api)

function futureDate(hoursAhead: number): { slot_date: string; start_time: string } {
  const d = new Date(Date.now() + hoursAhead * 60 * 60 * 1000)
  const slot_date = d.toISOString().split('T')[0]
  const start_time = `${String(d.getUTCHours()).padStart(2, '0')}:${String(d.getUTCMinutes()).padStart(2, '0')}`
  return { slot_date, start_time }
}

function makeAppt(overrides = {}) {
  const { slot_date, start_time } = futureDate(24)
  return {
    id: 1,
    patient: { id: 1, full_name: 'Alice Smith' },
    doctor: { id: 1, full_name: 'Dr. Rajan' },
    slot_date,
    start_time,
    status: 'scheduled',
    booked_at: new Date().toISOString(),
    ...overrides,
  }
}

beforeEach(() => vi.clearAllMocks())

test('shows cancel button for scheduled appointment (patient, outside cutoff)', () => {
  render(<AppointmentCard appt={makeAppt()} role="patient" onRefresh={() => {}} />)
  expect(screen.getByRole('button', { name: /cancel/i })).toBeInTheDocument()
})

test('hides cancel button for patient within 2-hour cutoff', () => {
  const { slot_date, start_time } = futureDate(1) // 1 hour ahead
  render(<AppointmentCard appt={makeAppt({ slot_date, start_time })} role="patient" onRefresh={() => {}} />)
  expect(screen.queryByRole('button', { name: /cancel/i })).not.toBeInTheDocument()
})

test('shows cancel button for staff regardless of time', () => {
  const { slot_date, start_time } = futureDate(1) // inside 2hr window
  render(<AppointmentCard appt={makeAppt({ slot_date, start_time })} role="staff" onRefresh={() => {}} />)
  expect(screen.getByRole('button', { name: /cancel/i })).toBeInTheDocument()
})

test('shows Mark Complete button for doctor on scheduled appointment', () => {
  render(<AppointmentCard appt={makeAppt()} role="doctor" onRefresh={() => {}} />)
  expect(screen.getByRole('button', { name: /mark complete/i })).toBeInTheDocument()
})

test('hides all action buttons on cancelled appointment', () => {
  render(<AppointmentCard appt={makeAppt({ status: 'cancelled' })} role="staff" onRefresh={() => {}} />)
  expect(screen.queryByRole('button', { name: /cancel/i })).not.toBeInTheDocument()
})

test('hides all action buttons on completed appointment', () => {
  render(<AppointmentCard appt={makeAppt({ status: 'completed' })} role="doctor" onRefresh={() => {}} />)
  expect(screen.queryByRole('button', { name: /mark complete/i })).not.toBeInTheDocument()
  expect(screen.queryByRole('button', { name: /cancel/i })).not.toBeInTheDocument()
})

test('calls cancel API and refreshes on cancel click', async () => {
  const onRefresh = vi.fn()
  mockedApi.put.mockResolvedValueOnce({ data: { status: 'cancelled' } })
  render(<AppointmentCard appt={makeAppt()} role="staff" onRefresh={onRefresh} />)
  fireEvent.click(screen.getByRole('button', { name: /cancel/i }))
  await waitFor(() => {
    expect(mockedApi.put).toHaveBeenCalledWith('/appointments/1/cancel')
    expect(onRefresh).toHaveBeenCalled()
  })
})

test('calls complete API and refreshes on mark complete click', async () => {
  const onRefresh = vi.fn()
  mockedApi.put.mockResolvedValueOnce({ data: { status: 'completed' } })
  render(<AppointmentCard appt={makeAppt()} role="doctor" onRefresh={onRefresh} />)
  fireEvent.click(screen.getByRole('button', { name: /mark complete/i }))
  await waitFor(() => {
    expect(mockedApi.put).toHaveBeenCalledWith('/appointments/1/complete')
    expect(onRefresh).toHaveBeenCalled()
  })
})

test('displays doctor name for patient role', () => {
  render(<AppointmentCard appt={makeAppt()} role="patient" onRefresh={() => {}} />)
  expect(screen.getByText('Dr. Rajan')).toBeInTheDocument()
})

test('displays patient name for staff role', () => {
  render(<AppointmentCard appt={makeAppt()} role="staff" onRefresh={() => {}} />)
  expect(screen.getByText('Alice Smith')).toBeInTheDocument()
})

test('shows SCHEDULED status badge', () => {
  render(<AppointmentCard appt={makeAppt()} role="patient" onRefresh={() => {}} />)
  expect(screen.getByText('SCHEDULED')).toBeInTheDocument()
})

test('shows CANCELLED status badge', () => {
  render(<AppointmentCard appt={makeAppt({ status: 'cancelled' })} role="patient" onRefresh={() => {}} />)
  expect(screen.getByText('CANCELLED')).toBeInTheDocument()
})
