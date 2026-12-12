import api from './client'

export async function getEvents() {
  const response = await api.get('/events')
  return response.data
}

export async function searchEvents(filters = {}) {
  const params = Object.fromEntries(
    Object.entries(filters).filter(
      ([, value]) =>
        value !== '' &&
        value !== null &&
        value !== undefined
    )
  )

  const response = await api.get('/events/search', {
    params
  })

  return response.data
}

export async function bookTickets(eventId, tickets) {
  const response = await api.post(
    `/events/${eventId}/book`,
    { tickets }
  )

  return response.data
}