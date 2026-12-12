import { useState, useEffect, useRef } from 'react'
import { X, LoaderCircle } from 'lucide-react'
import { getApiError } from '../utils/apiError.js'

function toLocalDateTime(value) {
  if (!value) return ''

  const date = new Date(value)

  const localDate = new Date(
    date.getTime() - date.getTimezoneOffset() * 60000
  )

  return localDate.toISOString().slice(0, 16)
}

export default function EventForm({
  event = null,
  onSubmit,
  onClose
}) {
  const editing = Boolean(event)
  const dialogRef = useRef(null)

  const [form, setForm] = useState({
    event_code: event?.event_code ?? '',
    name: event?.name ?? '',
    venue: event?.venue ?? '',
    category: event?.category ?? '',
    event_datetime: toLocalDateTime(event?.event_datetime),
    ticket_price: event?.ticket_price ?? '',
    seats_available: event?.seats_available ?? ''
  })

  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const dialog = dialogRef.current

    if (typeof dialog.showModal === 'function') {
      dialog.showModal()
    } else {
      dialog.setAttribute('open', '')
    }

    return () => {
      if (typeof dialog.close === 'function') {
        dialog.close()
      } else {
        dialog.removeAttribute('open')
      }
    }
  }, [])

  const fields = [
    {
      name: 'event_code',
      label: 'Event code',
      maxLength: 50
    },
    {
      name: 'name',
      label: 'Event name',
      maxLength: 150
    },
    {
      name: 'venue',
      label: 'Venue',
      maxLength: 200
    },
    {
      name: 'category',
      label: 'Category',
      maxLength: 100
    },
    {
      name: 'event_datetime',
      label: 'Event date and time',
      type: 'datetime-local'
    },
    {
      name: 'ticket_price',
      label: 'Ticket price (₹)',
      type: 'number',
      min: 0,
      max: 99999999.99,
      step: '0.01'
    }
  ]

  if (!editing) {
    fields.push({
      name: 'seats_available',
      label: 'Available seats',
      type: 'number',
      min: 0,
      max: 2147483647,
      step: 1
    })
  }

  function handleChange(e) {
    const { name, value } = e.target

    setForm(previous => ({
      ...previous,
      [name]: value
    }))
  }

  async function handleSubmit(e) {
    e.preventDefault()

    setSubmitting(true)
    setError('')

    try {
      const payload = {
        event_code: form.event_code.trim(),
        name: form.name.trim(),
        venue: form.venue.trim(),
        category: form.category.trim(),
        event_datetime: new Date(
          form.event_datetime
        ).toISOString(),
        ticket_price: form.ticket_price
      }

      if (!editing) {
        payload.seats_available = Number(
          form.seats_available
        )
      }

      await onSubmit(payload)
    } catch (error) {
      setError(getApiError(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="event-form-title"
      onCancel={e => {
        e.preventDefault()
        if (!submitting) onClose()
      }}
      className="fixed inset-0 m-auto w-[calc(100%-2rem)]
        max-w-2xl max-h-[90vh] overflow-y-auto rounded-2xl
        p-6 shadow-2xl backdrop:bg-slate-950/60"
    >
      <div className="flex items-center justify-between mb-6">

        <div>
          <h2
            id="event-form-title"
            className="text-2xl font-bold"
          >
            {editing ? 'Edit event' : 'Create event'}
          </h2>

          <p className="text-sm text-slate-500 mt-1">
            {editing
              ? 'Update your event information.'
              : 'Add a new event to Eventora.'}
          </p>
        </div>

        <button
          aria-label="Close event form"
          disabled={submitting}
          onClick={onClose}
        >
          <X size={24} />
        </button>

      </div>

      {error && (
        <p
          role="alert"
          className="bg-red-50 text-red-700 p-3 rounded-lg mb-4"
        >
          {error}
        </p>
      )}

      <form onSubmit={handleSubmit}>

        <div className="grid sm:grid-cols-2 gap-5">

          {fields.map(field => (
            <div key={field.name}>

              <label
                htmlFor={`event-${field.name}`}
                className="block text-sm font-medium
                  text-slate-700 mb-2"
              >
                {field.label}
              </label>

              <input
                id={`event-${field.name}`}
                name={field.name}
                type={field.type || 'text'}
                value={form[field.name]}
                onChange={handleChange}
                maxLength={field.maxLength}
                min={field.min}
                max={field.max}
                step={field.step}
                required
                disabled={submitting}
                className="w-full border border-slate-300
                  rounded-lg px-3 py-3 outline-none
                  focus:ring-2 focus:ring-indigo-500"
              />

            </div>
          ))}

        </div>

        {editing && (
          <p className="bg-indigo-50 text-indigo-700
            text-sm rounded-lg p-3 mt-5">
            To increase event capacity, use the Add seats option.
          </p>
        )}

        <div className="flex gap-3 mt-7">

          <button
            type="button"
            disabled={submitting}
            onClick={onClose}
            className="flex-1 border border-slate-300
              rounded-lg py-3 font-medium"
          >
            Cancel
          </button>

          <button
            type="submit"
            disabled={submitting}
            className="flex-1 bg-indigo-600 text-white
              rounded-lg py-3 font-medium flex items-center
              justify-center gap-2 disabled:opacity-50"
          >
            {submitting ? (
              <>
                <LoaderCircle size={18} className="animate-spin" />
                Saving...
              </>
            ) : editing ? 'Save changes' : 'Create event'}
          </button>

        </div>

      </form>
    </dialog>
  )
}