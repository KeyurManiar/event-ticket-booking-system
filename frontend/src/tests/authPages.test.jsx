import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { describe, it, expect, vi } from 'vitest'
import Login from '../pages/Login.jsx'
import Register from '../pages/Register.jsx'
import { AuthContext } from '../context/authState'

function renderPage(Page, auth) {
  return render(
    <MemoryRouter>
      <AuthContext.Provider value={auth}>
        <Page />
      </AuthContext.Provider>
    </MemoryRouter>
  )
}

describe('Authentication pages', () => {
  it('submits login credentials', async () => {
    const login = vi.fn().mockResolvedValue({ role: 'user' })

    renderPage(Login, { login })

    await userEvent.type(
      screen.getByLabelText('Email address'),
      'user@example.com'
    )

    await userEvent.type(
      screen.getByLabelText('Password'),
      'Test@12345'
    )

    await userEvent.click(
      screen.getByRole('button', { name: 'Sign in' })
    )

    expect(login).toHaveBeenCalledWith({
      email: 'user@example.com',
      password: 'Test@12345'
    })
  })

  it('submits registration details', async () => {
    const register = vi.fn().mockResolvedValue({})

    renderPage(Register, { register })

    await userEvent.type(
      screen.getByLabelText('Full name'),
      'Test User'
    )

    await userEvent.type(
      screen.getByLabelText('Email address'),
      'user@example.com'
    )

    await userEvent.type(
      screen.getByLabelText('Password'),
      'Test@12345'
    )

    await userEvent.click(
      screen.getByRole('button', { name: 'Create account' })
    )

    expect(register).toHaveBeenCalledWith({
      name: 'Test User',
      email: 'user@example.com',
      password: 'Test@12345'
    })
  })

  it('displays invalid login errors', async () => {
    const login = vi.fn().mockRejectedValue({
      response: {
        data: { detail: 'Invalid email or password' }
      }
    })

    renderPage(Login, { login })

    await userEvent.type(
      screen.getByLabelText('Email address'),
      'user@example.com'
    )

    await userEvent.type(
      screen.getByLabelText('Password'),
      'wrongpassword'
    )

    await userEvent.click(
      screen.getByRole('button', { name: 'Sign in' })
    )

    expect(
      await screen.findByRole('alert')
    ).toHaveTextContent('Invalid email or password')
  })
})