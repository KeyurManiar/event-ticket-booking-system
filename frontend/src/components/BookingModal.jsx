import { useState, useEffect, useRef } from 'react'
import { X, Plus, Minus, Ticket, LoaderCircle } from 'lucide-react'
import { formatPrice } from '../utils/formatters'
import { getApiError } from '../utils/apiError'

export default function BookingModal({ event, onClose, onConfirm }) {
  const [quantity, setQuantity] = useState(1)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const dialogRef = useRef(null)

  const total = Number(event.ticket_price) * quantity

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

  async function handleConfirm() {
    setSubmitting(true)
    setError('')

    try {
      await onConfirm(quantity)
    } catch (error) {
      setError(getApiError(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="booking-title"
      onCancel={e => {
        e.preventDefault()
        if (!submitting) onClose()
      }}
      className="fixed inset-0 m-auto w-[calc(100%-2rem)]
        max-w-md rounded-2xl p-6 shadow-2xl
        backdrop:bg-slate-950/60"
    >
      <div className="flex items-center justify-between mb-5">

        <h2 id="booking-title" className="text-xl font-bold">
          Book your tickets
        </h2>

        <button
          aria-label="Close booking"
          disabled={submitting}
          onClick={onClose}
        >
          <X size={24} />
        </button>

      </div>

      <div className="bg-indigo-50 rounded-xl p-4 mb-6">

        <Ticket className="text-indigo-600 mb-2" />

        <h3 className="font-bold text-lg">
          {event.name}
        </h3>

        <p className="text-sm text-slate-600 mt-1">
          {formatPrice(event.ticket_price)} per ticket
        </p>

        <p className="text-sm text-emerald-600 mt-1">
          {event.seats_available} seats available
        </p>

      </div>

      {error && (
        <p
          role="alert"
          className="bg-red-50 text-red-700
            rounded-lg p-3 mb-4 text-sm"
        >
          {error}
        </p>
      )}

      <div className="flex items-center justify-between mb-6">

        <span className="font-medium">
          Number of tickets
        </span>

        <div className="flex items-center gap-4">

          <button
            aria-label="Decrease tickets"
            disabled={quantity <= 1 || submitting}
            onClick={() => setQuantity(q => q - 1)}
            className="border rounded-lg p-2 disabled:opacity-30"
          >
            <Minus size={18} />
          </button>

          <output
            aria-label="Ticket quantity"
            className="font-bold"
          >
            {quantity}
          </output>

          <button
            aria-label="Increase tickets"
            disabled={
              quantity >= event.seats_available || submitting
            }
            onClick={() => setQuantity(q => q + 1)}
            className="border rounded-lg p-2 disabled:opacity-30"
          >
            <Plus size={18} />
          </button>

        </div>
      </div>

      <div className="border-t border-slate-200 pt-5
        flex items-center justify-between mb-6">

        <span className="text-slate-600">
          Total amount
        </span>

        <span className="text-2xl font-bold text-indigo-600">
          {formatPrice(total)}
        </span>

      </div>

      <button
        disabled={submitting || quantity > event.seats_available}
        onClick={handleConfirm}
        className="w-full bg-indigo-600 hover:bg-indigo-700
          text-white rounded-xl py-3 font-semibold
          flex items-center justify-center gap-2
          disabled:opacity-50"
      >
        {submitting ? (
          <>
            <LoaderCircle
              size={20}
              className="animate-spin"
            />
            Booking...
          </>
        ) : 'Confirm booking'}
      </button>

    </dialog>
  )
}