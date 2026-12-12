import { useEffect, useRef, useState } from 'react'
import { AlertTriangle, Ticket, X } from 'lucide-react'
import { getApiError } from '../utils/apiError.js'

export default function AdminActionDialog({
  event,
  action,
  onClose,
  onConfirm
}) {
  const deleting = action === 'delete'

  const dialogRef = useRef(null)

  const [seats, setSeats] = useState('')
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

  async function handleSubmit(e) {
    e.preventDefault()

    setError('')

    const quantity = Number(seats)

    if (
      !deleting &&
      (!Number.isInteger(quantity) ||
        quantity < 1 ||
        quantity > 2147483647)
    ) {
      setError('Enter a valid positive whole number.')
      return
    }

    setSubmitting(true)

    try {
      await onConfirm(deleting ? undefined : quantity)
    } catch (error) {
      setError(getApiError(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="admin-action-title"
      onCancel={e => {
        e.preventDefault()
        if (!submitting) onClose()
      }}
      className="fixed inset-0 m-auto w-[calc(100%-2rem)]
        max-w-md rounded-2xl p-6 shadow-2xl
        backdrop:bg-slate-950/60"
    >
      <div className="flex justify-between items-start mb-4">

        {deleting ? (
          <AlertTriangle size={36} className="text-red-500" />
        ) : (
          <Ticket size={36} className="text-indigo-600" />
        )}

        <button
          aria-label="Close dialog"
          disabled={submitting}
          onClick={onClose}
        >
          <X size={24} />
        </button>

      </div>

      <h2 id="admin-action-title" className="text-xl font-bold">
        {deleting ? 'Delete event?' : 'Add additional seats'}
      </h2>

      <p className="text-slate-600 mt-3">
        {deleting
          ? `Are you sure you want to delete ${event.name}?`
          : `Increase available seats for ${event.name}.`}
      </p>

      {deleting ? (
        <p className="text-red-600 text-sm mt-3">
          Events with confirmed bookings cannot be deleted.
        </p>
      ) : (
        <p className="text-sm text-slate-500 mt-3">
          Currently available: {event.seats_available} seats
        </p>
      )}

      {error && (
        <p
          role="alert"
          className="bg-red-50 text-red-700 rounded-lg p-3 mt-4"
        >
          {error}
        </p>
      )}

      <form onSubmit={handleSubmit}>

        {!deleting && (
          <div className="mt-5">

            <label
              htmlFor="additional-seats"
              className="block text-sm font-medium mb-2"
            >
              Additional seats
            </label>

            <input
              id="additional-seats"
              type="number"
              min="1"
              max="2147483647"
              step="1"
              required
              value={seats}
              disabled={submitting}
              onChange={e => setSeats(e.target.value)}
              className="w-full border border-slate-300
                rounded-lg px-3 py-3 outline-none
                focus:ring-2 focus:ring-indigo-500"
            />

          </div>
        )}

        <div className="flex gap-3 mt-6">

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
            className={`flex-1 rounded-lg py-3
              text-white font-medium disabled:opacity-50 ${
                deleting ? 'bg-red-600' : 'bg-indigo-600'
              }`}
          >
            {submitting
              ? 'Processing...'
              : deleting
                ? 'Confirm deletion'
                : 'Confirm additional seats'}
          </button>

        </div>

      </form>
    </dialog>
  )
}