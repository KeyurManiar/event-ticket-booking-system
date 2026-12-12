import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowRight, LoaderCircle } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuth } from '../context/useAuth'
import { getApiError } from '../utils/apiError'
import AuthLayout from '../components/AuthLayout'

export default function Register() {
  const { register } = useAuth()
  const navigate = useNavigate()

  const [form, setForm] = useState({
    name: '',
    email: '',
    password: ''
  })

  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  function handleChange(event) {
    const { name, value } = event.target

    setForm(previous => ({
      ...previous,
      [name]: value
    }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSubmitting(true)

    try {
      await register(form)
      toast.success('Account created successfully!')
      navigate('/login', { replace: true })
    } catch (error) {
      setError(getApiError(error))
    } finally {
      setSubmitting(false)
    }
  }

  const fields = [
    {
      name: 'name',
      label: 'Full name',
      type: 'text',
      placeholder: 'Your full name',
      minLength: 2,
      maxLength: 100,
      autoComplete: 'name'
    },
    {
      name: 'email',
      label: 'Email address',
      type: 'email',
      placeholder: 'you@example.com',
      maxLength: 255,
      autoComplete: 'email'
    },
    {
      name: 'password',
      label: 'Password',
      type: 'password',
      placeholder: 'At least 8 characters',
      minLength: 8,
      maxLength: 128,
      autoComplete: 'new-password'
    }
  ]

  return (
    <AuthLayout>
      <h1 className="text-3xl font-bold text-slate-900">
        Create your account
      </h1>

      <p className="text-slate-500 mt-2 mb-8">
        Join Eventora and start discovering amazing events.
      </p>

      {error && (
        <div role="alert" className="bg-red-50 text-red-700
          border border-red-200 rounded-xl p-4 mb-5 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">

        {fields.map(field => (
          <div key={field.name}>
            <label
              htmlFor={field.name}
              className="block font-medium mb-2"
            >
              {field.label}
            </label>

            <input
              id={field.name}
              name={field.name}
              type={field.type}
              placeholder={field.placeholder}
              minLength={field.minLength}
              maxLength={field.maxLength}
              autoComplete={field.autoComplete}
              value={form[field.name]}
              onChange={handleChange}
              required
              className="w-full border border-slate-300 rounded-xl
                px-4 py-3 outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
        ))}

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
              Creating account...
            </>
          ) : (
            <>
              Create account <ArrowRight size={18} />
            </>
          )}
        </button>
      </form>

      <p className="text-center text-slate-500 mt-8">
        Already have an account?{' '}
        <Link to="/login" className="text-indigo-600 font-semibold">
          Sign in
        </Link>
      </p>
    </AuthLayout>
  )
}