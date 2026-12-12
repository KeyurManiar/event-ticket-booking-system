import { Ticket, ArrowRight } from 'lucide-react'

function App() {
  return (
    <main className="min-h-screen bg-slate-950 flex items-center justify-center p-6">
      <div className="max-w-3xl text-center">

        <div className="inline-flex items-center gap-3 mb-8">
          <div className="bg-indigo-600 p-3 rounded-xl">
            <Ticket className="text-white" size={32} />
          </div>

          <span className="text-3xl font-bold text-white">
            Eventora.
          </span>
        </div>

        <p className="text-indigo-400 font-semibold tracking-widest mb-5">
          DISCOVER. BOOK. EXPERIENCE.
        </p>

        <h1 className="text-4xl md:text-6xl font-bold text-white leading-tight">
          Your next unforgettable experience starts here.
        </h1>

        <p className="text-slate-400 text-lg mt-6">
          Discover exciting events, book your tickets,
          and create lasting memories.
        </p>

        <div className="inline-flex items-center gap-3 bg-indigo-600 text-white px-7 py-4 rounded-xl font-semibold mt-8">
          Eventora is getting ready
          <ArrowRight size={20} />
        </div>

        <p className="text-slate-500 text-sm mt-12">
          React + Tailwind CSS + FastAPI + PostgreSQL
        </p>

      </div>
    </main>
  )
}

export default App