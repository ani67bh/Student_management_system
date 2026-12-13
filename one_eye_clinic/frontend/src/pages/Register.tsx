import { FormEvent, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'

export default function Register() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ full_name: '', email: '', password: '', date_of_birth: '', contact_number: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  function update(field: string, value: string) {
    setForm(f => ({ ...f, [field]: value }))
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await api.post('/auth/register', form)
      navigate('/login', { state: { message: 'Registration successful. Please sign in.' } })
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const field = (label: string, key: string, type = 'text') => (
    <div style={{ marginBottom: 12 }}>
      <label htmlFor={key}>{label}</label>
      <input
        id={key} type={type} value={form[key as keyof typeof form]}
        onChange={e => update(key, e.target.value)} required
        style={{ display: 'block', width: '100%', padding: 8, marginTop: 4 }}
      />
    </div>
  )

  return (
    <div style={{ maxWidth: 440, margin: '60px auto', padding: 24, border: '1px solid #ddd', borderRadius: 8 }}>
      <h2>Patient Registration</h2>
      <form onSubmit={handleSubmit}>
        {field('Full Name', 'full_name')}
        {field('Email', 'email', 'email')}
        {field('Password (min 8 chars)', 'password', 'password')}
        {field('Date of Birth', 'date_of_birth', 'date')}
        {field('Contact Number', 'contact_number', 'tel')}
        {error && <p style={{ color: 'red', fontSize: 14 }}>{error}</p>}
        <button type="submit" disabled={loading} style={{ width: '100%', padding: 10, marginTop: 8 }}>
          {loading ? 'Registering…' : 'Create Account'}
        </button>
      </form>
      <p style={{ marginTop: 16, fontSize: 14 }}>Already have an account? <a href="/login">Sign in</a></p>
    </div>
  )
}
