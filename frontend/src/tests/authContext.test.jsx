import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { AuthProvider } from '../context/AuthContext.jsx'
import { useAuth } from '../context/useAuth'
import * as authApi from '../api/auth'

vi.mock('../api/auth')

const testUser = {
  id: 1,
  name: 'Test User',
  email: 'user@example.com',
  role: 'user'
}

function TestComponent() {
  const { user, loading, login, logout } = useAuth()

  if (loading) return <p>Loading</p>

  return (
    <div>
      <p>{user ? user.name : 'Guest'}</p>

      <button onClick={() => login({
        email: 'user@example.com',
        password: 'Test@12345'
      })}>
        Login
      </button>

      <button onClick={logout}>Logout</button>
    </div>
  )
}

function renderAuth() {
  return render(
    <AuthProvider>
      <TestComponent />
    </AuthProvider>
  )
}

describe('Authentication context', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.resetAllMocks()

    authApi.loginUser.mockResolvedValue({
      access_token: 'test-token'
    })

    authApi.getCurrentUser.mockResolvedValue(testUser)
  })

  it('starts as a guest without a token', async () => {
    renderAuth()

    expect(await screen.findByText('Guest'))
      .toBeInTheDocument()
  })

  it('logs in and stores the authentication token', async () => {
    renderAuth()

    await userEvent.click(
      await screen.findByRole('button', { name: 'Login' })
    )

    expect(await screen.findByText('Test User'))
      .toBeInTheDocument()

    expect(localStorage.getItem('eventora_token'))
      .toBe('test-token')
  })

  it('restores an existing session', async () => {
    localStorage.setItem('eventora_token', 'test-token')

    renderAuth()

    expect(await screen.findByText('Test User'))
      .toBeInTheDocument()
  })

  it('clears an invalid session', async () => {
    localStorage.setItem('eventora_token', 'invalid-token')

    authApi.getCurrentUser.mockRejectedValue({
      response: { status: 401 }
    })

    renderAuth()

    expect(await screen.findByText('Guest'))
      .toBeInTheDocument()

    expect(localStorage.getItem('eventora_token'))
      .toBeNull()
  })

  it('clears the session on logout', async () => {
    localStorage.setItem('eventora_token', 'test-token')

    renderAuth()

    await screen.findByText('Test User')

    await userEvent.click(
      screen.getByRole('button', { name: 'Logout' })
    )

    await waitFor(() => {
      expect(screen.getByText('Guest')).toBeInTheDocument()
    })

    expect(localStorage.getItem('eventora_token'))
      .toBeNull()
  })
})