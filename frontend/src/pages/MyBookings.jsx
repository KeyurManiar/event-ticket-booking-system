import { useEffect, useState, useCallback } from 'react'
import {
  Ticket,
  CalendarDays,
  MapPin,
  LoaderCircle,
  RefreshCw,
  AlertTriangle
} from 'lucide-react'

import { Link } from 'react-router-dom'
import toast from 'react-hot-toast'

import Navbar from '../components/Navbar.jsx'

import {
  getMyBookings,
  cancelBooking
} from '../api/bookings.js'

import {
  formatPrice,
  formatDate
} from '../utils/formatters.js'

import { getApiError } from '../utils/apiError.js'

export default function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedBooking, setSelectedBooking] = useState(null)
  const [cancelling, setCancelling] = useState(false)

  const loadBookings = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      setBookings(await getMyBookings())
    } catch (error) {
      setError(getApiError(error))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true

    async function initializeBookings() {
      try {
        const data = await getMyBookings()

        if (active) setBookings(data)
      } catch (error) {
        if (active) setError(getApiError(error))
      } finally {
        if (active) setLoading(false)
      }
    }

    initializeBookings()

    return () => {
      active = false
    }
  }, [])

  async function handleCancellation() {
    setCancelling(true)
    setError('')

    try {
      await cancelBooking(selectedBooking.id)

      toast.success('Booking cancelled successfully!')

      setSelectedBooking(null)

      await loadBookings()
    } catch (error) {
      toast.error(getApiError(error))
      setError(getApiError(error))
      setSelectedBooking(null)
    } finally {
      setCancelling(false)
    }
  }

  const confirmedCount = bookings.filter(
    booking => booking.status === 'confirmed'
  ).length

  const cancelledCount = bookings.filter(
    booking => booking.status === 'cancelled'
  ).length

  return (
    <div className="min-h-screen bg-slate-50">

      <Navbar />

      <section className="bg-slate-950 text-white">
        <div className="max-w-7xl mx-auto px-5 py-10">

          <p className="text-indigo-400 text-sm font-semibold
            tracking-widest mb-3">
            YOUR RESERVATIONS
          </p>

          <h1 className="text-4xl font-bold">
            My Bookings
          </h1>

          <p className="text-slate-400 mt-3">
            View and manage all your event reservations.
          </p>

        </div>
      </section>

      <main className="max-w-7xl mx-auto px-5 py-8">

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">

          {[
            {
              label: 'Total bookings',
              value: bookings.length,
              color: 'text-indigo-600'
            },
            {
              label: 'Confirmed bookings',
              value: confirmedCount,
              color: 'text-emerald-600'
            },
            {
              label: 'Cancelled bookings',
              value: cancelledCount,
              color: 'text-red-600'
            }
          ].map(item => (
            <div
              key={item.label}
              className="bg-white border border-slate-200
                rounded-xl p-5 shadow-sm"
            >
              <p className="text-sm text-slate-500">
                {item.label}
              </p>

              <p className={`text-3xl font-bold mt-2 ${item.color}`}>
                {item.value}
              </p>
            </div>
          ))}

        </div>

        <div className="flex items-center justify-between mb-5">

          <h2 className="text-2xl font-bold">
            Booking history
          </h2>

          <button
            disabled={loading || cancelling}
            onClick={loadBookings}
            className="flex items-center gap-2 border
              border-slate-300 rounded-lg px-4 py-2 text-sm"
          >
            <RefreshCw size={16} />
            Refresh
          </button>

        </div>

        {error && (
          <p
            role="alert"
            className="bg-red-50 text-red-700 rounded-xl p-4 mb-5"
          >
            {error}
          </p>
        )}

        {loading ? (
          <div className="flex justify-center py-20">
            <LoaderCircle
              size={40}
              className="animate-spin text-indigo-600"
            />
          </div>
        ) : bookings.length === 0 ? (
          <div className="bg-white border border-slate-200
            rounded-2xl text-center py-16 px-5">

            <Ticket
              size={48}
              className="mx-auto text-indigo-400 mb-4"
            />

            <h3 className="text-xl font-bold">
              No bookings yet
            </h3>

            <p className="text-slate-500 mt-2">
              Discover events and book your first ticket.
            </p>

            <Link
              to="/events"
              className="inline-block bg-indigo-600 text-white
                rounded-lg px-5 py-3 mt-5"
            >
              Explore events
            </Link>

          </div>
        ) : (
          <div className="space-y-4">

            {bookings.map(booking => (
              <article
                key={booking.id}
                className="bg-white border border-slate-200
                  rounded-2xl p-6 shadow-sm"
              >

                <div className="flex flex-wrap items-start
                  justify-between gap-4">

                  <div>
                    <p className="text-xs text-indigo-600
                      font-semibold mb-2">
                      BOOKING #{booking.id} · {booking.event_code}
                    </p>

                    <h3 className="text-xl font-bold">
                      {booking.event_name}
                    </h3>
                  </div>

                  <span className={`rounded-full px-3 py-1
                    text-sm font-medium ${
                      booking.status === 'confirmed'
                        ? 'bg-emerald-100 text-emerald-700'
                        : 'bg-red-100 text-red-700'
                    }`}>
                    {booking.status === 'confirmed'
                      ? 'Confirmed'
                      : 'Cancelled'}
                  </span>

                </div>

                <div className="grid sm:grid-cols-2
                  lg:grid-cols-4 gap-4 mt-5 text-sm">

                  <div>
                    <p className="text-slate-500 flex gap-2">
                      <CalendarDays size={16} />
                      Event date
                    </p>

                    <p className="font-medium mt-1">
                      {formatDate(booking.event_datetime)}
                    </p>
                  </div>

                  <div>
                    <p className="text-slate-500 flex gap-2">
                      <MapPin size={16} />
                      Venue
                    </p>

                    <p className="font-medium mt-1">
                      {booking.event_venue}
                    </p>
                  </div>

                  <div>
                    <p className="text-slate-500 flex gap-2">
                      <Ticket size={16} />
                      Tickets
                    </p>

                    <p className="font-medium mt-1">
                      {booking.tickets}
                    </p>
                  </div>

                  <div>
                    <p className="text-slate-500">
                      Total booking amount
                    </p>

                    <p className="font-bold text-indigo-600 mt-1">
                      {formatPrice(booking.total_price)}
                    </p>
                  </div>

                </div>

                <div className="border-t border-slate-100
                  mt-5 pt-4 flex flex-wrap items-center
                  justify-between gap-3">

                  <p className="text-xs text-slate-500">
                    Booked on {formatDate(booking.booking_datetime)}
                  </p>

                  <button
                    disabled={
                      !booking.can_cancel ||
                      cancelling ||
                      new Date(booking.event_datetime) <= new Date()
                    }
                    onClick={() => setSelectedBooking(booking)}
                    className="border border-red-200 text-red-600
                      rounded-lg px-4 py-2 text-sm font-medium
                      hover:bg-red-50 disabled:opacity-40"
                  >
                    {booking.can_cancel &&
                      new Date(booking.event_datetime) > new Date()
                      ? 'Cancel booking'
                      : 'Cancellation unavailable'}
                  </button>

                </div>

              </article>
            ))}

          </div>
        )}

      </main>

      {selectedBooking && (
        <div className="fixed inset-0 z-50 bg-slate-950/60
          flex items-center justify-center p-4">

          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="cancel-title"
            className="bg-white rounded-2xl p-6
              w-full max-w-md shadow-2xl"
          >

            <AlertTriangle
              size={36}
              className="text-red-500 mb-4"
            />

            <h2 id="cancel-title" className="text-xl font-bold">
              Cancel your booking?
            </h2>

            <p className="text-slate-600 mt-3">
              You are cancelling {selectedBooking.tickets} ticket(s)
              for {selectedBooking.event_name}.
              This action cannot be undone.
            </p>

            <div className="flex gap-3 mt-6">

              <button
                disabled={cancelling}
                onClick={() => setSelectedBooking(null)}
                className="flex-1 border border-slate-300
                  rounded-lg py-3 font-medium"
              >
                Keep booking
              </button>

              <button
                disabled={cancelling}
                onClick={handleCancellation}
                className="flex-1 bg-red-600 text-white
                  rounded-lg py-3 font-medium disabled:opacity-50"
              >
                {cancelling
                  ? 'Cancelling...'
                  : 'Confirm cancellation'}
              </button>

            </div>

          </section>
        </div>
      )}

    </div>
  )
}