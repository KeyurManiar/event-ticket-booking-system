import { Ticket, CalendarDays, ShieldCheck } from 'lucide-react'

export default function AuthLayout({ children }) {
  return (
    <main className="min-h-screen grid lg:grid-cols-2">

      <section className="hidden lg:flex bg-slate-950 text-white
        flex-col justify-between p-14">

        <div className="flex items-center gap-3">
          <div className="bg-indigo-600 p-3 rounded-xl">
            <Ticket size={28} />
          </div>
          <span className="text-3xl font-bold">Eventora.</span>
        </div>

        <div>
          <p className="text-indigo-400 font-semibold tracking-widest mb-5">
            DISCOVER. BOOK. EXPERIENCE.
          </p>

          <h1 className="text-5xl font-bold leading-tight">
            Great experiences begin with a ticket.
          </h1>

          <p className="text-slate-400 text-lg mt-6">
            Discover exciting events and book your next
            unforgettable experience.
          </p>

          <div className="space-y-5 mt-12">
            <div className="flex items-center gap-3">
              <CalendarDays className="text-indigo-400" />
              Discover upcoming events
            </div>

            <div className="flex items-center gap-3">
              <ShieldCheck className="text-indigo-400" />
              Secure and reliable ticket booking
            </div>
          </div>
        </div>

        <p className="text-slate-500 text-sm">
          Eventora · Event Ticket Booking System
        </p>
      </section>

      <section className="flex items-center justify-center p-6 sm:p-12 bg-white">
        <div className="w-full max-w-md">

          <div className="flex items-center gap-2 lg:hidden mb-10">
            <Ticket className="text-indigo-600" size={30} />
            <span className="text-2xl font-bold">Eventora.</span>
          </div>

          {children}
        </div>
      </section>

    </main>
  )
}