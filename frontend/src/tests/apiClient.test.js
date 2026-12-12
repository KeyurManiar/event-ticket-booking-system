import { describe, it, expect, beforeEach } from 'vitest'
import api from '../api/client'

describe('API client', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('uses the configured backend URL', () => {
    expect(api.defaults.baseURL).toBe(
      import.meta.env.VITE_API_BASE_URL ||
      'http://localhost:8000/api'
    )
  })

  it('attaches the stored authentication token', async () => {
    localStorage.setItem('eventora_token', 'test-token')

    const response = await api.get('/events', {
      adapter: async (config) => ({
        data: config.headers.get('Authorization'),
        status: 200,
        statusText: 'OK',
        headers: {},
        config
      })
    })

    expect(response.data).toBe('Bearer test-token')
  })

  it('does not attach a token when logged out', async () => {
    const response = await api.get('/events', {
      adapter: async (config) => ({
        data: config.headers.get('Authorization'),
        status: 200,
        statusText: 'OK',
        headers: {},
        config
      })
    })

    expect(response.data).toBeUndefined()
  })
})