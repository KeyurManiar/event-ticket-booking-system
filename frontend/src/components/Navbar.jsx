import { Ticket, CalendarDays, LogOut, LayoutDashboard } from 'lucide-react'
import { NavLink } from 'react-router-dom'
import { useAuth } from '../context/useAuth'

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth()

  const linkClass = ({ isActive }) =>
    `flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition ${
      isActive
        ? 'bg-indigo-600 text-white'
        : 'text-slate-300 hover:bg-slate-800'
    }`

  return (
    <header className="bg-slate-950 text-white">
      <nav className="max-w-7xl mx-auto px-5 py-4 flex flex-wrap
        items-center justify-between gap-4">

        <NavLink to="/events" className="flex items-center gap-2">
          <div className="bg-indigo-600 rounded-lg p-2">
            <Ticket size={24} />
          </div>
          <span className="text-2xl font-bold">Eventora.</span>
        </NavLink>

        <div className="flex flex-wrap items-center gap-2">
          <NavLink to="/events" className={linkClass}>
            <CalendarDays size={18} />
            Events
          </NavLink>

          <NavLink to="/bookings" className={linkClass}>
            <Ticket size={18} />
            My Bookings
          </NavLink>

          {isAdmin && (
            <NavLink to="/admin" className={linkClass}>
              <LayoutDashboard size={18} />
              Admin
            </NavLink>
          )}
        </div>

        <div className="flex items-center gap-4">
          <span className="text-sm text-slate-300">
            {user?.name}
          </span>

          <button
            onClick={logout}
            className="flex items-center gap-2 border border-slate-700
              rounded-lg px-3 py-2 hover:bg-slate-800 text-sm"
          >
            <LogOut size={17} />
            Logout
          </button>
        </div>

      </nav>
    </header>
  )
}