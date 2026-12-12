import api from './client'

export async function getMyBookings() {
  const response = await api.get('/bookings/me')
  return response.data
}

export async function cancelBooking(bookingId) {
  const response = await api.post(
    `/bookings/${bookingId}/cancel`
  )

  return response.data
}