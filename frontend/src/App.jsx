import {
  BrowserRouter,
  Routes,
  Route,
  Navigate
} from 'react-router-dom'

import { Toaster } from 'react-hot-toast'

import { AuthProvider } from './context/AuthContext.jsx'
import { useAuth } from './context/useAuth.js'

import ProtectedRoute from './routes/ProtectedRoute.jsx'

import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import Events from './pages/Events.jsx'

function DashboardPlaceholder({ title }) {
  const { user, logout } = useAuth()

  return (
    <main className="min-h-screen bg-slate-50 p-8">
      <div className="max-w-6xl mx-auto">

        <div className="flex items-center justify-between">

          <h1 className="text-3xl font-bold">
            {title}
          </h1>

          <button
            onClick={logout}
            className="bg-indigo-600 text-white px-5 py-2 rounded-lg"
          >
            Logout
          </button>

        </div>

        <p className="mt-5 text-slate-600">
          Welcome, {user.name}
        </p>

        <p className="mt-2 text-slate-500">
          Logged in as: {user.role}
        </p>

      </div>
    </main>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>

        <Toaster position="top-right" />

        <Routes>

          <Route
            path="/"
            element={<Navigate to="/events" replace />}
          />

          <Route
            path="/login"
            element={<Login />}
          />

          <Route
            path="/register"
            element={<Register />}
          />

          <Route element={<ProtectedRoute />}>

            <Route
              path="/events"
              element={<Events />}
            />

            <Route
              path="/bookings"
              element={<DashboardPlaceholder title="My Bookings" />}
            />

          </Route>

          <Route element={<ProtectedRoute adminOnly />}>

            <Route
              path="/admin"
              element={<DashboardPlaceholder title="Admin Dashboard" />}
            />

          </Route>

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />

        </Routes>

      </AuthProvider>
    </BrowserRouter>
  )
}