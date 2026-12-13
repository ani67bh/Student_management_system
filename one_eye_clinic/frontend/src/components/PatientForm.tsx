import { useState } from 'react'
import api from '../services/api'

interface Patient {
  id: number
  full_name: string
  email: string
  date_of_birth: string
  contact_number: string
  medical_notes: string | null
}

interface Props {
  patient: Patient
  readOnly?: boolean
  onSaved?: () => void
}

export default function PatientForm({ patient, readOnly = false, onSaved }: Props) {
  const [form, setForm] = useState({
    full_name: patient.full_name,
    contact_number: patient.contact_number,
    medical_notes: patient.medical_notes || '',
  })
  const [saving, setSaving] = useState(false)
  const [msg, setMsg] = useState('')

  async function handleSave() {
    setSaving(true)
    setMsg('')
    try {
      await api.put(`/patients/${patient.id}`, form)
      setMsg('Saved.')
      onSaved?.()
    } catch {
      setMsg('Save failed.')
    } finally {
      setSaving(false)
    }
  }

  const inputStyle = { display: 'block', width: '100%', padding: 7, marginTop: 4, background: readOnly ? '#f9fafb' : '#fff' }

  return (
    <div style={{ padding: 16, border: '1px solid #e5e7eb', borderRadius: 6 }}>
      <div style={{ marginBottom: 10 }}>
        <label style={{ fontSize: 13 }}>Full Name</label>
        <input value={form.full_name} readOnly={readOnly}
          onChange={e => setForm(f => ({ ...f, full_name: e.target.value }))} style={inputStyle} />
      </div>
      <div style={{ marginBottom: 10 }}>
        <label style={{ fontSize: 13 }}>Email</label>
        <input value={patient.email} readOnly style={{ ...inputStyle, background: '#f9fafb' }} />
      </div>
      <div style={{ marginBottom: 10 }}>
        <label style={{ fontSize: 13 }}>Date of Birth</label>
        <input value={patient.date_of_birth} readOnly style={{ ...inputStyle, background: '#f9fafb' }} />
      </div>
      <div style={{ marginBottom: 10 }}>
        <label style={{ fontSize: 13 }}>Contact Number</label>
        <input value={form.contact_number} readOnly={readOnly}
          onChange={e => setForm(f => ({ ...f, contact_number: e.target.value }))} style={inputStyle} />
      </div>
      <div style={{ marginBottom: 10 }}>
        <label style={{ fontSize: 13 }}>Medical Notes</label>
        <textarea value={form.medical_notes} readOnly={readOnly} rows={3}
          onChange={e => setForm(f => ({ ...f, medical_notes: e.target.value }))}
          style={{ ...inputStyle, resize: 'vertical' }} />
      </div>
      {!readOnly && (
        <button onClick={handleSave} disabled={saving} style={{ padding: '6px 20px' }}>
          {saving ? 'Saving…' : 'Save'}
        </button>
      )}
      {msg && <span style={{ marginLeft: 12, fontSize: 13, color: msg === 'Saved.' ? 'green' : 'red' }}>{msg}</span>}
    </div>
  )
}
