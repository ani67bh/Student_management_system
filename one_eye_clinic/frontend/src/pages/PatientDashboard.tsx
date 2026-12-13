import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'
import AppointmentCard from '../components/AppointmentCard'
import SlotPicker from '../components/SlotPicker'

interface Doctor { id: number; full_name: string; specialization: string }
interface Appointment {
  id: number
  patient: { id: number; full_name: string }
  doctor: { id: number; full_name: string }
  slot_date: string
  start_time: string
  status: string
  booked_at: string
}

export default function PatientDashboard() {
  const { fullName, logout } = useAuth()
  const navigate = useNavigate()

  const [appointments, setAppointments] = useState<Appointment[]>([])
  const [doctors, setDoctors] = useState<Doctor[]>([])
  const [doctorsError, setDoctorsError] = useState('')

  const [doctorId, setDoctorId] = useState<number | ''>('')
  const [bookDate, setBookDate] = useState('')
  const [slotId, setSlotId] = useState<number | null>(null)
  const [booking, setBooking] = useState(false)
  const [bookMsg, setBookMsg] = useState('')

  function fetchAppointments() {
    api.get('/appointments').then(r => setAppointments(r.data)).catch(() => {})
  }

  useEffect(() => {
    fetchAppointments()
    api.get('/doctors')
      .then(r => setDoctors(r.data))
      .catch(() => setDoctorsError('Could not load doctors. Please refresh the page.'))
  }, [])

  const selectedDoctor = doctors.find(d => d.id === doctorId)

  async function handleBook() {
    if (!doctorId) { setBookMsg('Please select a doctor.'); return }
    if (!bookDate) { setBookMsg('Please select a date.'); return }
    if (!slotId) { setBookMsg('Please select an available time slot.'); return }

    setBooking(true); setBookMsg('')
    try {
      await api.post('/appointments', { timeslot_id: slotId })
      setBookMsg('Appointment booked successfully!')
      setSlotId(null)
      fetchAppointments()
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setBookMsg(msg || 'Booking failed. Please try again.')
    } finally {
      setBooking(false)
    }
  }

  function handleLogout() { logout(); navigate('/login') }

  const boxStyle = {
    padding: 14,
    background: '#f9fafb',
    border: '1px solid #e5e7eb',
    borderRadius: 6,
    marginBottom: 10,
  }

  const stepLabelStyle = { fontSize: 13, fontWeight: 600 as const, marginBottom: 8, display: 'block' as const }

  return (
    <div style={{ maxWidth: 700, margin: '0 auto', padding: 24 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2>Welcome, {fullName}</h2>
        <button onClick={handleLogout}>Logout</button>
      </div>

      {/* BOOKING SECTION */}
      <section style={{ marginBottom: 32 }}>
        <h3 style={{ marginBottom: 12 }}>Book an Appointment</h3>

        {/* Step 1: Doctor */}
        <div style={boxStyle}>
          <span style={stepLabelStyle}>Step 1 — Choose a Doctor</span>
          {doctorsError
            ? <p style={{ color: 'red', fontSize: 14 }}>{doctorsError}</p>
            : doctors.length === 0
              ? <p style={{ fontSize: 14, color: '#6b7280' }}>Loading doctors…</p>
              : (
                <select
                  value={doctorId}
                  onChange={e => {
                    setDoctorId(Number(e.target.value) || '')
                    setSlotId(null)
                    setBookMsg('')
                  }}
                  style={{ padding: 8, width: '100%', fontSize: 14 }}
                >
                  <option value="">— Select a doctor —</option>
                  {doctors.map(d => (
                    <option key={d.id} value={d.id}>
                      {d.full_name} — {d.specialization}
                    </option>
                  ))}
                </select>
              )
          }
        </div>

        {/* Step 2: Date — only visible once doctor chosen */}
        {doctorId && (
          <div style={boxStyle}>
            <span style={stepLabelStyle}>
              Step 2 — Choose a Date for {selectedDoctor?.full_name}
            </span>
            <input
              type="date"
              value={bookDate}
              min={new Date().toISOString().split('T')[0]}
              onChange={e => { setBookDate(e.target.value); setSlotId(null); setBookMsg('') }}
              style={{ padding: 8, fontSize: 14, width: 180 }}
            />
          </div>
        )}

        {/* Step 3: Time slot — only visible once date chosen */}
        {doctorId && bookDate && (
          <div style={boxStyle}>
            <span style={stepLabelStyle}>Step 3 — Choose an Available Time Slot</span>
            <SlotPicker
              doctorId={Number(doctorId)}
              date={bookDate}
              onSelect={id => { setSlotId(id); setBookMsg('') }}
              selectedSlotId={slotId}
            />
            {slotId && (
              <p style={{ fontSize: 13, color: '#2563eb', marginTop: 8 }}>
                Selected: {bookDate} at {/* we'll show this via the slot card styling */}
                <strong> slot confirmed</strong> — click below to book.
              </p>
            )}
          </div>
        )}

        {/* Step 4: Confirm */}
        {doctorId && bookDate && (
          <div>
            <button
              onClick={handleBook}
              disabled={booking || !slotId}
              style={{
                padding: '9px 28px',
                background: slotId ? '#2563eb' : '#93c5fd',
                color: '#fff',
                border: 'none',
                borderRadius: 4,
                fontSize: 14,
                cursor: slotId ? 'pointer' : 'not-allowed',
              }}
            >
              {booking ? 'Booking…' : 'Confirm Booking'}
            </button>
            {bookMsg && (
              <span style={{
                marginLeft: 12,
                fontSize: 14,
                color: bookMsg.includes('successfully') ? '#16a34a' : '#dc2626',
              }}>
                {bookMsg}
              </span>
            )}
          </div>
        )}
      </section>

      {/* APPOINTMENTS LIST */}
      <section>
        <h3>My Appointments</h3>
        {appointments.length === 0
          ? <p style={{ color: '#6b7280' }}>No appointments yet.</p>
          : appointments.map(a => (
            <AppointmentCard key={a.id} appt={a} role="patient" onRefresh={fetchAppointments} />
          ))
        }
      </section>
    </div>
  )
}
