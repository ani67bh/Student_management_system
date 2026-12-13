import { useEffect, useState } from 'react'
import api from '../services/api'

interface Slot { id: number; start_time: string; is_available: boolean }

interface Props {
  doctorId: number
  date: string
  onSelect: (slotId: number) => void
  selectedSlotId: number | null
}

export default function SlotPicker({ doctorId, date, onSelect, selectedSlotId }: Props) {
  const [slots, setSlots] = useState<Slot[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!doctorId || !date) return
    setLoading(true)
    api.get(`/doctors/${doctorId}/slots`, { params: { date } })
      .then(r => setSlots(r.data))
      .catch(() => setSlots([]))
      .finally(() => setLoading(false))
  }, [doctorId, date])

  if (loading) return <p style={{ fontSize: 14 }}>Loading available slots…</p>
  if (!slots.length) return (
    <p style={{ fontSize: 14, color: '#6b7280' }}>
      No time slots available for this date. Please try another date or contact the clinic to add slots.
    </p>
  )

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 8 }}>
      {slots.map(slot => (
        <button
          key={slot.id}
          disabled={!slot.is_available}
          onClick={() => slot.is_available && onSelect(slot.id)}
          style={{
            padding: '6px 14px',
            borderRadius: 4,
            border: selectedSlotId === slot.id ? '2px solid #2563eb' : '1px solid #d1d5db',
            background: !slot.is_available ? '#f3f4f6' : selectedSlotId === slot.id ? '#eff6ff' : '#fff',
            color: !slot.is_available ? '#9ca3af' : '#111827',
            cursor: slot.is_available ? 'pointer' : 'not-allowed',
            fontSize: 13,
          }}
        >
          {slot.start_time}
        </button>
      ))}
    </div>
  )
}
