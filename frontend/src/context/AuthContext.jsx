import { useEffect, useState } from 'react'
import { AuthContext } from './authState'
import {
  loginUser,
  registerUser,
  getCurrentUser
} from '../api/auth'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true

    async function restoreSession() {
      try {
        const token = localStorage.getItem('eventora_token')

        if (token) {
          const profile = await getCurrentUser()

          if (active) setUser(profile)
        }
      } catch (error) {
        if (active && error.response?.status === 401) {
          localStorage.removeItem('eventora_token')
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    restoreSession()

    return () => {
      active = false
    }
  }, [])

  async function login(credentials) {
    const data = await loginUser(credentials)

    localStorage.setItem('eventora_token', data.access_token)

    try {
      const profile = await getCurrentUser()
      setUser(profile)
      return profile
    } catch (error) {
      localStorage.removeItem('eventora_token')
      setUser(null)
      throw error
    }
  }

  async function register(userData) {
    return registerUser(userData)
  }

  function logout() {
    localStorage.removeItem('eventora_token')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{
      user,
      loading,
      login,
      register,
      logout,
      isAuthenticated: Boolean(user),
      isAdmin: user?.role === 'admin'
    }}>
      {children}
    </AuthContext.Provider>
  )
}