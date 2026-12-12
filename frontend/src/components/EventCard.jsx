import {
  CalendarDays,
  MapPin,
  Ticket,
  Music,
  Trophy,
  Laptop,
  Palette,
  ArrowRight
} from 'lucide-react'

import { formatPrice, formatDate } from '../utils/formatters'

function getCategoryStyle(category) {
  const value = category.toLowerCase()

  if (value.includes('music') || value.includes('concert')) {
    return {
      gradient: 'from-purple-700 to-indigo-500',
      Icon: Music
    }
  }

  if (value.includes('sport')) {
    return {
      gradient: 'from-emerald-700 to-teal-500',
      Icon: Trophy
    }
  }

  if (value.includes('tech')) {
    return {
      gradient: 'from-blue-700 to-cyan-500',
      Icon: Laptop
    }
  }

  if (value.includes('art')) {
    return {
      gradient: 'from-pink-700 to-rose-500',
      Icon: Palette
    }
  }

  return {
    gradient: 'from-slate-800 to-indigo-600',
    Icon: Ticket
  }
}

export default function EventCard({ event, onBook }) {
  const { gradient, Icon } = getCategoryStyle(event.category)

  const soldOut = event.seats_available === 0
  const ended = new Date(event.event_datetime) <= new Date()

  return (
    <article className="bg-white rounded-2xl overflow-hidden
      border border-slate-200 shadow-sm hover:shadow-lg
      transition flex flex-col">

      <div className={`relative h-44 bg-gradient-to-br ${gradient}
        flex items-center justify-center`}>

        <Icon size={76} className="text-white opacity-70" />

        <span className="absolute top-4 left-4 bg-white/20
          text-white px-3 py-1 rounded-full text-xs font-semibold">
          {event.category}
        </span>

        {soldOut && (
          <span className="absolute top-4 right-4 bg-red-600
            text-white px-3 py-1 rounded-full text-xs">
            Sold out
          </span>
        )}
      </div>

      <div className="p-5 flex flex-col flex-1">

        <p className="text-xs text-indigo-600 font-semibold mb-2">
          {event.event_code}
        </p>

        <h2 className="text-xl font-bold text-slate-900 mb-4">
          {event.name}
        </h2>

        <div className="space-y-3 text-sm text-slate-600">
          <div className="flex items-center gap-2">
            <CalendarDays size={17} className="text-indigo-600" />
            {formatDate(event.event_datetime)}
          </div>

          <div className="flex items-center gap-2">
            <MapPin size={17} className="text-indigo-600" />
            {event.venue}
          </div>

          <div className="flex items-center gap-2">
            <Ticket size={17} className="text-indigo-600" />
            <span className={soldOut ? 'text-red-600' : 'text-emerald-600'}>
              {event.seats_available} seats available
            </span>
          </div>
        </div>

        <div className="flex items-center justify-between
          border-t border-slate-100 mt-6 pt-4 gap-3">

          <div>
            <p className="text-xs text-slate-500">Per ticket</p>
            <p className="text-xl font-bold text-slate-900">
              {formatPrice(event.ticket_price)}
            </p>
          </div>

          <button
            disabled={soldOut || ended}
            onClick={() => onBook(event)}
            className="flex items-center gap-2 bg-indigo-600
              hover:bg-indigo-700 text-white rounded-lg px-4 py-2.5
              text-sm font-semibold disabled:bg-slate-300 transition"
          >
            {ended ? 'Event ended' : soldOut ? 'Sold out' : 'Book tickets'}

            {!soldOut && !ended && <ArrowRight size={16} />}
          </button>
        </div>

      </div>
    </article>
  )
}