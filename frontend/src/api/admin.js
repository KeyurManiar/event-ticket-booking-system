import api from './client'

export async function createEvent(eventData) {
  const response = await api.post(
    '/events',
    eventData
  )

  return response.data
}

export async function updateEvent(eventId, eventData) {
  const response = await api.put(
    `/events/${eventId}`,
    eventData
  )

  return response.data
}

export async function deleteEvent(eventId) {
  await api.delete(`/events/${eventId}`)
}

export async function addSeats(eventId, seats) {
  const response = await api.post(
    `/events/${eventId}/add-seats`,
    { seats }
  )

  return response.data
}