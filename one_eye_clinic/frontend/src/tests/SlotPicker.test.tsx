import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { vi } from 'vitest'
import SlotPicker from '../components/SlotPicker'
import api from '../services/api'

vi.mock('../services/api', () => ({
  default: { get: vi.fn() },
}))

const mockedApi = vi.mocked(api)

beforeEach(() => vi.clearAllMocks())

const mockSlots = [
  { id: 1, start_time: '09:00', is_available: true },
  { id: 2, start_time: '09:30', is_available: false },
  { id: 3, start_time: '10:00', is_available: true },
]

test('shows loading state while fetching', () => {
  mockedApi.get.mockImplementation(() => new Promise(() => {}))
  render(<SlotPicker doctorId={1} date="2027-01-10" onSelect={() => {}} selectedSlotId={null} />)
  expect(screen.getByText(/loading/i)).toBeInTheDocument()
})

test('renders available and unavailable slots', async () => {
  mockedApi.get.mockResolvedValueOnce({ data: mockSlots })
  render(<SlotPicker doctorId={1} date="2027-01-10" onSelect={() => {}} selectedSlotId={null} />)
  await waitFor(() => {
    expect(screen.getByText('09:00')).toBeInTheDocument()
    expect(screen.getByText('09:30')).toBeInTheDocument()
    expect(screen.getByText('10:00')).toBeInTheDocument()
  })
})

test('unavailable slot button is disabled', async () => {
  mockedApi.get.mockResolvedValueOnce({ data: mockSlots })
  render(<SlotPicker doctorId={1} date="2027-01-10" onSelect={() => {}} selectedSlotId={null} />)
  await waitFor(() => {
    const btn = screen.getByText('09:30').closest('button')
    expect(btn).toBeDisabled()
  })
})

test('calls onSelect with slot id when available slot is clicked', async () => {
  const onSelect = vi.fn()
  mockedApi.get.mockResolvedValueOnce({ data: mockSlots })
  render(<SlotPicker doctorId={1} date="2027-01-10" onSelect={onSelect} selectedSlotId={null} />)
  await waitFor(() => screen.getByText('09:00'))
  fireEvent.click(screen.getByText('09:00'))
  expect(onSelect).toHaveBeenCalledWith(1)
})

test('does not call onSelect when unavailable slot is clicked', async () => {
  const onSelect = vi.fn()
  mockedApi.get.mockResolvedValueOnce({ data: mockSlots })
  render(<SlotPicker doctorId={1} date="2027-01-10" onSelect={onSelect} selectedSlotId={null} />)
  await waitFor(() => screen.getByText('09:30'))
  fireEvent.click(screen.getByText('09:30'))
  expect(onSelect).not.toHaveBeenCalled()
})

test('shows empty message when no slots available', async () => {
  mockedApi.get.mockResolvedValueOnce({ data: [] })
  render(<SlotPicker doctorId={1} date="2027-01-10" onSelect={() => {}} selectedSlotId={null} />)
  await waitFor(() => {
    expect(screen.getByText(/no time slots available/i)).toBeInTheDocument()
  })
})

test('fetches slots whenever doctorId or date changes', async () => {
  mockedApi.get.mockResolvedValue({ data: mockSlots })
  const { rerender } = render(
    <SlotPicker doctorId={1} date="2027-01-10" onSelect={() => {}} selectedSlotId={null} />
  )
  await waitFor(() => expect(mockedApi.get).toHaveBeenCalledTimes(1))

  rerender(<SlotPicker doctorId={1} date="2027-01-11" onSelect={() => {}} selectedSlotId={null} />)
  await waitFor(() => expect(mockedApi.get).toHaveBeenCalledTimes(2))
})

test('selected slot has highlighted border style', async () => {
  mockedApi.get.mockResolvedValueOnce({ data: mockSlots })
  render(<SlotPicker doctorId={1} date="2027-01-10" onSelect={() => {}} selectedSlotId={1} />)
  await waitFor(() => screen.getByText('09:00'))
  const btn = screen.getByText('09:00').closest('button')
  expect(btn?.style.border).toContain('2px')
})
