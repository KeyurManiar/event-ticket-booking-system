import {
  BrowserRouter,
  Routes,
  Route,
  Navigate
} from 'react-router-dom'

import { Toaster } from 'react-hot-toast'

import { AuthProvider } from './context/AuthContext.jsx'

import ProtectedRoute from './routes/ProtectedRoute.jsx'

import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import Events from './pages/Events.jsx'
import MyBookings from './pages/MyBookings.jsx'
import AdminDashboard from './pages/AdminDashboard.jsx'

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

          <Route path="/login" element={<Login />} />

          <Route path="/register" element={<Register />} />

          <Route element={<ProtectedRoute />}>

            <Route path="/events" element={<Events />} />

            <Route path="/bookings" element={<MyBookings />} />

          </Route>

          <Route element={<ProtectedRoute adminOnly />}>

            <Route path="/admin" element={<AdminDashboard />} />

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