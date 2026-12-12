import { describe, it, expect, vi, beforeEach } from 'vitest'
import api from '../api/client'

import {
  getMyBookings,
  cancelBooking
} from '../api/bookings'

vi.mock('../api/client')

beforeEach(() => {
  vi.resetAllMocks()
})

describe('Booking API', () => {
  it('fetches current user bookings', async () => {
    const bookings = [
      {
        id: 1,
        tickets: 2,
        status: 'confirmed'
      }
    ]

    api.get.mockResolvedValue({ data: bookings })

    expect(await getMyBookings()).toEqual(bookings)

    expect(api.get).toHaveBeenCalledWith('/bookings/me')
  })

  it('cancels a booking using its ID', async () => {
    const booking = {
      id: 5,
      status: 'cancelled'
    }

    api.post.mockResolvedValue({ data: booking })

    expect(await cancelBooking(5)).toEqual(booking)

    expect(api.post).toHaveBeenCalledWith(
      '/bookings/5/cancel'
    )
  })
})