import { useEffect, useState, useRef, useCallback } from 'react'
import { CalendarDays, LoaderCircle, RefreshCw } from 'lucide-react'
import toast from 'react-hot-toast'

import Navbar from '../components/Navbar.jsx'
import EventCard from '../components/EventCard.jsx'
import EventFilters from '../components/EventFilters.jsx'
import BookingModal from '../components/BookingModal.jsx'

import {
  getEvents,
  searchEvents,
  bookTickets
} from '../api/events.js'

import { getApiError } from '../utils/apiError.js'

const emptyFilters = {
  name: '',
  venue: '',
  category: '',
  start_date: '',
  end_date: '',
  min_price: '',
  max_price: ''
}

function prepareFilters(filters) {
  return {
    ...filters,

    start_date: filters.start_date
      ? new Date(`${filters.start_date}T00:00:00`).toISOString()
      : '',

    end_date: filters.end_date
      ? new Date(`${filters.end_date}T23:59:59.999`).toISOString()
      : ''
  }
}

export default function Events() {
  const [events, setEvents] = useState([])
  const [filters, setFilters] = useState({ ...emptyFilters })
  const [activeFilters, setActiveFilters] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedEvent, setSelectedEvent] = useState(null)

  const requestId = useRef(0)

  const invalidateRequests = useCallback(() => {
  requestId.current += 1
}, [])

  const loadEvents = useCallback(async (searchFilters = null) => {
    const currentRequest = ++requestId.current

    setLoading(true)
    setError('')

    try {
      const data = searchFilters
        ? await searchEvents(prepareFilters(searchFilters))
        : await getEvents()

      if (currentRequest === requestId.current) {
        setEvents(data)
      }
    } catch (error) {
      if (currentRequest === requestId.current) {
        setError(getApiError(error))
      }
    } finally {
      if (currentRequest === requestId.current) {
        setLoading(false)
      }
    }
  }, [])

  useEffect(() => {
  let active = true

  async function initializeEvents() {
    try {
      const data = await getEvents()

      if (active) {
        setEvents(data)
      }
    } catch (error) {
      if (active) {
        setError(getApiError(error))
      }
    } finally {
      if (active) {
        setLoading(false)
      }
    }
  }

  initializeEvents()

  return () => {
    active = false
    invalidateRequests()
  }
}, [invalidateRequests])

  function handleFilterChange(name, value) {
    setFilters(previous => ({
      ...previous,
      [name]: value
    }))
  }

  function handleSearch() {
    if (
      filters.start_date &&
      filters.end_date &&
      filters.start_date > filters.end_date
    ) {
      setError('Start date must be before or equal to end date.')
      return
    }

    if (
      filters.min_price !== '' &&
      filters.max_price !== '' &&
      Number(filters.min_price) > Number(filters.max_price)
    ) {
      setError('Minimum price cannot exceed maximum price.')
      return
    }

    setActiveFilters({ ...filters })
    loadEvents(filters)
  }

  function handleReset() {
    setFilters({ ...emptyFilters })
    setActiveFilters(null)
    loadEvents()
  }

  async function handleBooking(quantity) {
    await bookTickets(selectedEvent.id, quantity)

    toast.success('Tickets booked successfully!')

    setSelectedEvent(null)

    await loadEvents(activeFilters)
  }

  return (
    <div className="min-h-screen bg-slate-50">

      <Navbar />

      <section className="bg-slate-950 text-white">
        <div className="max-w-7xl mx-auto px-5 py-12">

          <p className="text-indigo-400 text-sm font-semibold
            tracking-widest mb-3">
            YOUR NEXT EXPERIENCE
          </p>

          <h1 className="text-4xl md:text-5xl font-bold">
            Discover amazing events.
          </h1>

          <p className="text-slate-400 mt-4 max-w-xl">
            Explore upcoming events, find your favourites
            and reserve your tickets with Eventora.
          </p>

        </div>
      </section>

      <main className="max-w-7xl mx-auto px-5 py-8">

        <EventFilters
          filters={filters}
          onChange={handleFilterChange}
          onSearch={handleSearch}
          onReset={handleReset}
          loading={loading}
        />

        <div className="flex items-center justify-between
          mt-8 mb-5 gap-3">

          <div>
            <h2 className="text-2xl font-bold">
              Upcoming events
            </h2>

            <p className="text-sm text-slate-500 mt-1">
              {events.length} events found
            </p>
          </div>

          <button
            disabled={loading}
            onClick={() => loadEvents(activeFilters)}
            className="flex items-center gap-2 border
              border-slate-300 rounded-lg px-4 py-2 text-sm
              disabled:opacity-50"
          >
            <RefreshCw size={16} />
            Refresh
          </button>

        </div>

        {error && (
          <div
            role="alert"
            className="bg-red-50 border border-red-200
              text-red-700 p-4 rounded-xl mb-5"
          >
            {error}
          </div>
        )}

        {loading ? (
          <div className="flex justify-center py-20">
            <LoaderCircle
              className="animate-spin text-indigo-600"
              size={40}
            />
          </div>
        ) : events.length === 0 ? (
          <div className="bg-white rounded-2xl border
            border-slate-200 text-center py-16 px-5">

            <CalendarDays
              className="mx-auto text-indigo-400 mb-4"
              size={48}
            />

            <h3 className="text-xl font-bold">
              No events found
            </h3>

            <p className="text-slate-500 mt-2">
              Try changing your filters or check back later.
            </p>

            <button
              onClick={handleReset}
              className="mt-5 text-indigo-600 font-semibold"
            >
              Clear filters
            </button>

          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">

            {events.map(event => (
              <EventCard
                key={event.id}
                event={event}
                onBook={setSelectedEvent}
              />
            ))}

          </div>
        )}

      </main>

      {selectedEvent && (
        <BookingModal
          event={selectedEvent}
          onClose={() => setSelectedEvent(null)}
          onConfirm={handleBooking}
        />
      )}

    </div>
  )
}