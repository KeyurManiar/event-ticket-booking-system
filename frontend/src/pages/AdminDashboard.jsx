import { useEffect, useState, useCallback } from 'react'

import {
  Plus,
  Pencil,
  Trash2,
  Ticket,
  CalendarDays,
  Users,
  RefreshCw,
  LoaderCircle
} from 'lucide-react'

import toast from 'react-hot-toast'

import Navbar from '../components/Navbar.jsx'
import EventForm from '../components/EventForm.jsx'
import AdminActionDialog from '../components/AdminActionDialog.jsx'

import { getEvents } from '../api/events.js'

import {
  createEvent,
  updateEvent,
  deleteEvent,
  addSeats
} from '../api/admin.js'

import {
  formatPrice,
  formatDate
} from '../utils/formatters.js'

import { getApiError } from '../utils/apiError.js'

export default function AdminDashboard() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [modal, setModal] = useState(null)

  const loadEvents = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      setEvents(await getEvents())
    } catch (error) {
      setError(getApiError(error))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true

    async function initializeEvents() {
      try {
        const data = await getEvents()

        if (active) setEvents(data)
      } catch (error) {
        if (active) setError(getApiError(error))
      } finally {
        if (active) setLoading(false)
      }
    }

    initializeEvents()

    return () => {
      active = false
    }
  }, [])

  async function handleSaveEvent(payload) {
    if (modal.type === 'edit') {
      await updateEvent(modal.event.id, payload)

      toast.success('Event updated successfully!')
    } else {
      await createEvent(payload)

      toast.success('Event created successfully!')
    }

    setModal(null)

    await loadEvents()
  }

  async function handleAction(quantity) {
    if (modal.type === 'delete') {
      await deleteEvent(modal.event.id)

      toast.success('Event deleted successfully!')
    } else {
      await addSeats(modal.event.id, quantity)

      toast.success('Additional seats added successfully!')
    }

    setModal(null)

    await loadEvents()
  }

  const availableSeats = events.reduce(
    (total, event) => total + event.seats_available,
    0
  )

  const soldOutEvents = events.filter(
    event => event.seats_available === 0
  ).length

  const statistics = [
    {
      label: 'Upcoming events',
      value: events.length,
      Icon: CalendarDays,
      color: 'text-indigo-600',
      background: 'bg-indigo-50'
    },
    {
      label: 'Available seats',
      value: availableSeats,
      Icon: Ticket,
      color: 'text-emerald-600',
      background: 'bg-emerald-50'
    },
    {
      label: 'Sold-out events',
      value: soldOutEvents,
      Icon: Users,
      color: 'text-red-600',
      background: 'bg-red-50'
    }
  ]

  return (
    <div className="min-h-screen bg-slate-50">

      <Navbar />

      <section className="bg-slate-950 text-white">

        <div className="max-w-7xl mx-auto px-5 py-10">

          <p className="text-indigo-400 text-sm font-semibold
            tracking-widest mb-3">
            ADMINISTRATION
          </p>

          <h1 className="text-4xl font-bold">
            Admin Dashboard
          </h1>

          <p className="text-slate-400 mt-3">
            Create and manage your events from one place.
          </p>

        </div>

      </section>

      <main className="max-w-7xl mx-auto px-5 py-8">

        <div className="grid sm:grid-cols-3 gap-4 mb-8">

          {statistics.map(item => (
            <div
              key={item.label}
              className="bg-white border border-slate-200
                rounded-2xl p-5 shadow-sm"
            >

              <div className={`w-11 h-11 rounded-xl
                flex items-center justify-center mb-4
                ${item.background} ${item.color}`}>

                <item.Icon size={23} />

              </div>

              <p className="text-sm text-slate-500">
                {item.label}
              </p>

              <p className={`text-3xl font-bold mt-2 ${item.color}`}>
                {item.value}
              </p>

            </div>
          ))}

        </div>

        <div className="flex flex-wrap items-center
          justify-between gap-4 mb-6">

          <div>

            <h2 className="text-2xl font-bold">
              Manage events
            </h2>

            <p className="text-sm text-slate-500 mt-1">
              Manage upcoming events and ticket availability.
            </p>

          </div>

          <div className="flex gap-3">

            <button
              aria-label="Refresh events"
              disabled={loading || Boolean(modal)}
              onClick={loadEvents}
              className="border border-slate-300
                rounded-lg px-4 py-2.5"
            >
              <RefreshCw size={18} />
            </button>

            <button
              onClick={() => setModal({ type: 'create' })}
              className="bg-indigo-600 hover:bg-indigo-700
                text-white rounded-lg px-4 py-2.5
                font-medium flex items-center gap-2"
            >
              <Plus size={20} />
              Create event
            </button>

          </div>

        </div>

        {error && (
          <p
            role="alert"
            className="bg-red-50 border border-red-200
              text-red-700 rounded-xl p-4 mb-5"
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
        ) : events.length === 0 ? (
          <div className="bg-white border border-slate-200
            rounded-2xl text-center py-16 px-5">

            <CalendarDays
              size={48}
              className="mx-auto text-indigo-400 mb-4"
            />

            <h3 className="text-xl font-bold">
              No events available
            </h3>

            <p className="text-slate-500 mt-2">
              Create an upcoming event to get started.
            </p>

          </div>
        ) : (
          <div className="bg-white border border-slate-200
            rounded-2xl shadow-sm overflow-x-auto">

            <table className="w-full text-left min-w-[800px]">

              <thead className="bg-slate-50 text-slate-600
                text-sm border-b border-slate-200">

                <tr>
                  <th className="p-5">Event</th>
                  <th className="p-5">Date and time</th>
                  <th className="p-5">Price</th>
                  <th className="p-5">Availability</th>
                  <th className="p-5">Actions</th>
                </tr>

              </thead>

              <tbody className="divide-y divide-slate-100">

                {events.map(event => (
                  <tr
                    key={event.id}
                    className="hover:bg-slate-50"
                  >

                    <td className="p-5">

                      <p className="font-semibold">
                        {event.name}
                      </p>

                      <p className="text-xs text-indigo-600 mt-1">
                        {event.event_code} · {event.category}
                      </p>

                      <p className="text-sm text-slate-500 mt-1">
                        {event.venue}
                      </p>

                    </td>

                    <td className="p-5 text-sm text-slate-600">
                      {formatDate(event.event_datetime)}
                    </td>

                    <td className="p-5 font-semibold">
                      {formatPrice(event.ticket_price)}
                    </td>

                    <td className="p-5">

                      <span className={`text-sm font-medium
                        rounded-full px-3 py-1 ${
                          event.seats_available > 0
                            ? 'bg-emerald-50 text-emerald-700'
                            : 'bg-red-50 text-red-700'
                        }`}>

                        {event.seats_available > 0
                          ? `${event.seats_available} seats`
                          : 'Sold out'}

                      </span>

                    </td>

                    <td className="p-5">

                      <div className="flex gap-2">

                        <button
                          aria-label={`Edit ${event.name}`}
                          title="Edit event"
                          onClick={() => setModal({
                            type: 'edit',
                            event
                          })}
                          className="bg-indigo-50 text-indigo-600
                            rounded-lg p-2.5 hover:bg-indigo-100"
                        >
                          <Pencil size={18} />
                        </button>

                        <button
                          aria-label={`Add seats to ${event.name}`}
                          title="Add seats"
                          onClick={() => setModal({
                            type: 'seats',
                            event
                          })}
                          className="bg-emerald-50 text-emerald-600
                            rounded-lg p-2.5 hover:bg-emerald-100"
                        >
                          <Plus size={18} />
                        </button>

                        <button
                          aria-label={`Delete ${event.name}`}
                          title="Delete event"
                          onClick={() => setModal({
                            type: 'delete',
                            event
                          })}
                          className="bg-red-50 text-red-600
                            rounded-lg p-2.5 hover:bg-red-100"
                        >
                          <Trash2 size={18} />
                        </button>

                      </div>

                    </td>

                  </tr>
                ))}

              </tbody>

            </table>

          </div>
        )}

      </main>

      {modal &&
        (modal.type === 'create' || modal.type === 'edit') && (
          <EventForm
            event={modal.event}
            onClose={() => setModal(null)}
            onSubmit={handleSaveEvent}
          />
        )}

      {modal &&
        (modal.type === 'delete' || modal.type === 'seats') && (
          <AdminActionDialog
            event={modal.event}
            action={modal.type}
            onClose={() => setModal(null)}
            onConfirm={handleAction}
          />
        )}

    </div>
  )
}