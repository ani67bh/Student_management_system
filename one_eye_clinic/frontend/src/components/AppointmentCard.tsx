import { useState } from 'react'
import api from '../services/api'

interface Appointment {
  id: number
  patient: { id: number; full_name: string }
  doctor: { id: number; full_name: string }
  slot_date: string
  start_time: string
  status: string
  booked_at: string
}

interface Props {
  appt: Appointment
  role: 'patient' | 'doctor' | 'staff'
  onRefresh: () => void
}

function canPatientCancel(slotDate: string, startTime: string): boolean {
  const slotDt = new Date(`${slotDate}T${startTime}:00Z`)
  const cutoff = new Date(Date.now() + 2 * 60 * 60 * 1000)
  return slotDt > cutoff
}

const statusColor: Record<string, string> = {
  scheduled: '#2563eb',
  cancelled: '#dc2626',
  completed: '#16a34a',
}

export default function AppointmentCard({ appt, role, onRefresh }: Props) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleCancel() {
    setLoading(true)
    setError('')
    try {
      await api.put(`/appointments/${appt.id}/cancel`)
      onRefresh()
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Cancel failed.')
    } finally {
      setLoading(false)
    }
  }

  async function handleComplete() {
    setLoading(true)
    setError('')
    try {
      await api.put(`/appointments/${appt.id}/complete`)
      onRefresh()
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Could not mark complete.')
    } finally {
      setLoading(false)
    }
  }

  const showCancel =
    appt.status === 'scheduled' &&
    (role === 'staff' || role === 'doctor' || (role === 'patient' && canPatientCancel(appt.slot_date, appt.start_time)))

  const showComplete = role === 'doctor' && appt.status === 'scheduled'

  return (
    <div style={{ border: '1px solid #e5e7eb', borderRadius: 6, padding: 16, marginBottom: 10 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          {role !== 'patient' && <strong>{appt.patient.full_name}</strong>}
          {role === 'patient' && <strong>{appt.doctor.full_name}</strong>}
          <div style={{ fontSize: 14, color: '#6b7280' }}>
            {appt.slot_date} at {appt.start_time}
          </div>
          {role === 'staff' && (
            <div style={{ fontSize: 13, color: '#6b7280' }}>Doctor: {appt.doctor.full_name}</div>
          )}
        </div>
        <span style={{ color: statusColor[appt.status] || '#374151', fontWeight: 600, fontSize: 13 }}>
          {appt.status.toUpperCase()}
        </span>
      </div>
      {error && <p style={{ color: 'red', fontSize: 13, marginTop: 6 }}>{error}</p>}
      <div style={{ marginTop: 10, display: 'flex', gap: 8 }}>
        {showCancel && (
          <button onClick={handleCancel} disabled={loading} style={{ padding: '4px 12px', fontSize: 13 }}>
            {loading ? '…' : 'Cancel'}
          </button>
        )}
        {showComplete && (
          <button onClick={handleComplete} disabled={loading}
            style={{ padding: '4px 12px', fontSize: 13, background: '#16a34a', color: '#fff', border: 'none', borderRadius: 4 }}>
            {loading ? '…' : 'Mark Complete'}
          </button>
        )}
      </div>
    </div>
  )
}
