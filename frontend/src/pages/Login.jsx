import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowRight, LoaderCircle } from 'lucide-react'
import { useAuth } from '../context/useAuth'
import { getApiError } from '../utils/apiError'
import AuthLayout from '../components/AuthLayout'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSubmitting(true)

    try {
      const user = await login({ email, password })

      navigate(
        user.role === 'admin' ? '/admin' : '/events',
        { replace: true }
      )
    } catch (error) {
      setError(getApiError(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout>
      <h1 className="text-3xl font-bold text-slate-900">
        Welcome back
      </h1>

      <p className="text-slate-500 mt-2 mb-8">
        Sign in to discover and book your next event.
      </p>

      {error && (
        <div role="alert" className="bg-red-50 text-red-700
          border border-red-200 rounded-xl p-4 mb-5 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">

        <div>
          <label htmlFor="email" className="block font-medium mb-2">
            Email address
          </label>

          <input
            id="email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            placeholder="you@example.com"
            required
            className="w-full border border-slate-300 rounded-xl
              px-4 py-3 outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div>
          <label htmlFor="password" className="block font-medium mb-2">
            Password
          </label>

          <input
            id="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            placeholder="Enter your password"
            required
            className="w-full border border-slate-300 rounded-xl
              px-4 py-3 outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-indigo-600 hover:bg-indigo-700
            text-white rounded-xl py-3.5 font-semibold
            flex items-center justify-center gap-2
            disabled:opacity-60 transition"
        >
          {submitting ? (
            <>
              <LoaderCircle className="animate-spin" size={20} />
              Signing in...
            </>
          ) : (
            <>
              Sign in <ArrowRight size={18} />
            </>
          )}
        </button>
      </form>

      <p className="text-center text-slate-500 mt-8">
        Don't have an account?{' '}
        <Link to="/register" className="text-indigo-600 font-semibold">
          Create account
        </Link>
      </p>
    </AuthLayout>
  )
}