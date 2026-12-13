import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'
import AppointmentCard from '../components/AppointmentCard'
import PatientForm from '../components/PatientForm'

interface Appointment {
  id: number; patient: { id: number; full_name: string }
  doctor: { id: number; full_name: string }; slot_date: string; start_time: string; status: string; booked_at: string
}
interface Patient {
  id: number; full_name: string; email: string; date_of_birth: string; contact_number: string; medical_notes: string | null
}

export default function DoctorDashboard() {
  const { fullName, logout } = useAuth()
  const navigate = useNavigate()
  const [appointments, setAppointments] = useState<Appointment[]>([])
  const [filterDate, setFilterDate] = useState('')
  const [selectedPatient, setSelectedPatient] = useState<Patient | null>(null)
  const [loadingPatient, setLoadingPatient] = useState(false)
  const [tab, setTab] = useState<'appointments' | 'patient'>('appointments')

  function fetchAppointments(date?: string) {
    const params = date ? { date } : {}
    api.get('/appointments', { params }).then(r => setAppointments(r.data)).catch(() => {})
  }

  useEffect(() => { fetchAppointments() }, [])

  async function viewPatient(patientId: number) {
    setLoadingPatient(true)
    try {
      const { data } = await api.get(`/patients/${patientId}`)
      setSelectedPatient(data)
      setTab('patient')
    } catch {
      alert('Could not load patient record.')
    } finally {
      setLoadingPatient(false)
    }
  }

  function handleLogout() { logout(); navigate('/login') }

  const tabStyle = (active: boolean) => ({
    padding: '8px 20px', marginRight: 4, border: 'none', borderBottom: active ? '2px solid #2563eb' : '2px solid transparent',
    background: 'none', cursor: 'pointer', fontWeight: active ? 600 : 400,
  })

  return (
    <div style={{ maxWidth: 700, margin: '0 auto', padding: 24 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2>Dr. {fullName}</h2>
        <button onClick={handleLogout}>Logout</button>
      </div>

      <div style={{ borderBottom: '1px solid #e5e7eb', marginBottom: 20 }}>
        <button style={tabStyle(tab === 'appointments')} onClick={() => setTab('appointments')}>My Appointments</button>
        {selectedPatient && (
          <button style={tabStyle(tab === 'patient')} onClick={() => setTab('patient')}>Patient Record</button>
        )}
      </div>

      {tab === 'appointments' && (
        <>
          <div style={{ display: 'flex', gap: 10, marginBottom: 16, alignItems: 'center' }}>
            <label style={{ fontSize: 14 }}>Filter by date:</label>
            <input
              type="date"
              value={filterDate}
              onChange={e => { setFilterDate(e.target.value); fetchAppointments(e.target.value || undefined) }}
              style={{ padding: 6 }}
            />
            {filterDate && (
              <button onClick={() => { setFilterDate(''); fetchAppointments() }}
                style={{ fontSize: 12, padding: '4px 10px' }}>
                Clear
              </button>
            )}
          </div>
          {appointments.length === 0
            ? <p style={{ color: '#6b7280' }}>No appointments{filterDate ? ` on ${filterDate}` : ''} scheduled.</p>
            : appointments.map(a => (
              <div key={a.id}>
                <AppointmentCard appt={a} role="doctor" onRefresh={fetchAppointments} />
                {a.status === 'scheduled' && (
                  <button onClick={() => viewPatient(a.patient.id)} disabled={loadingPatient}
                    style={{ fontSize: 12, marginTop: -6, marginBottom: 10, padding: '3px 10px' }}>
                    View Patient Record
                  </button>
                )}
              </div>
            ))
          }
        </>
      )}

      {tab === 'patient' && selectedPatient && (
        <>
          <h3>Patient: {selectedPatient.full_name}</h3>
          <PatientForm patient={selectedPatient} readOnly />
        </>
      )}
    </div>
  )
}
