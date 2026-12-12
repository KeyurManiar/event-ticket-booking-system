import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { MemoryRouter } from 'react-router-dom'

import MyBookings from '../pages/MyBookings.jsx'
import {
  getMyBookings,
  cancelBooking
} from '../api/bookings'

vi.mock('../api/bookings')

vi.mock('../components/Navbar.jsx', () => ({
  default: () => <nav>Navigation</nav>
}))

const booking = {
  id: 1,
  event_id: 2,
  event_name: 'Music Festival',
  event_code: 'EVT001',
  event_venue: 'Mumbai Arena',
  event_datetime: '2099-12-25T18:00:00Z',
  booking_datetime: '2026-12-12T10:00:00Z',
  tickets: 2,
  total_price: '1000.00',
  status: 'confirmed',
  can_cancel: true
}

beforeEach(() => {
  vi.resetAllMocks()
})

describe('MyBookings', () => {
  it('displays booking history', async () => {
    getMyBookings.mockResolvedValue([booking])

    render(
  <MemoryRouter>
    <MyBookings />
  </MemoryRouter>
)

    expect(
      await screen.findByText('Music Festival')
    ).toBeInTheDocument()

    expect(
      screen.getByText('Confirmed')
    ).toBeInTheDocument()
  })

  it('displays an empty state', async () => {
    getMyBookings.mockResolvedValue([])

    render(
  <MemoryRouter>
    <MyBookings />
  </MemoryRouter>
)

    expect(
      await screen.findByText('No bookings yet')
    ).toBeInTheDocument()
  })

  it('disables cancellation for ineligible bookings', async () => {
    getMyBookings.mockResolvedValue([
      {
        ...booking,
        can_cancel: false
      }
    ])

    render(
  <MemoryRouter>
    <MyBookings />
  </MemoryRouter>
)

    expect(
      await screen.findByRole('button', {
        name: 'Cancellation unavailable'
      })
    ).toBeDisabled()
  })

  it('cancels an eligible booking', async () => {
    getMyBookings
      .mockResolvedValueOnce([booking])
      .mockResolvedValue([
        {
          ...booking,
          status: 'cancelled',
          can_cancel: false
        }
      ])

    cancelBooking.mockResolvedValue({
      id: 1,
      status: 'cancelled'
    })

    render(
  <MemoryRouter>
    <MyBookings />
  </MemoryRouter>
)

    await userEvent.click(
      await screen.findByRole('button', {
        name: 'Cancel booking'
      })
    )

    await userEvent.click(
      screen.getByRole('button', {
        name: 'Confirm cancellation'
      })
    )

    await waitFor(() => {
      expect(cancelBooking).toHaveBeenCalledWith(1)
    })

    expect(
      await screen.findByText('Cancelled')
    ).toBeInTheDocument()
  })
})