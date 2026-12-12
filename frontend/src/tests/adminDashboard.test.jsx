import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'

import AdminDashboard from '../pages/AdminDashboard.jsx'

import { getEvents } from '../api/events'
import { deleteEvent, addSeats } from '../api/admin'

vi.mock('../api/events')
vi.mock('../api/admin')

vi.mock('../components/Navbar.jsx', () => ({
  default: () => <nav>Navigation</nav>
}))

const event = {
  id: 1,
  event_code: 'EVT001',
  name: 'Music Festival',
  venue: 'Mumbai Arena',
  category: 'Music',
  event_datetime: '2099-12-25T18:00:00Z',
  ticket_price: '500.00',
  seats_available: 100
}

beforeEach(() => {
  vi.resetAllMocks()
  getEvents.mockResolvedValue([event])
})

describe('AdminDashboard', () => {
  it('displays existing events', async () => {
    render(<AdminDashboard />)

    expect(
      await screen.findByText('Music Festival')
    ).toBeInTheDocument()
  })

  it('opens the event creation form', async () => {
    render(<AdminDashboard />)

    await userEvent.click(
      screen.getByRole('button', { name: 'Create event' })
    )

    expect(
      screen.getByLabelText('Event code')
    ).toBeInTheDocument()
  })

  it('opens the event editing form', async () => {
    render(<AdminDashboard />)

    await userEvent.click(
      await screen.findByRole('button', {
        name: 'Edit Music Festival'
      })
    )

    expect(
      screen.getByLabelText('Event name')
    ).toHaveValue('Music Festival')
  })

  it('deletes an event after confirmation', async () => {
    deleteEvent.mockResolvedValue({})

    render(<AdminDashboard />)

    await userEvent.click(
      await screen.findByRole('button', {
        name: 'Delete Music Festival'
      })
    )

    getEvents.mockResolvedValue([])

    await userEvent.click(
      screen.getByRole('button', {
        name: 'Confirm deletion'
      })
    )

    expect(deleteEvent).toHaveBeenCalledWith(1)

    expect(
      await screen.findByText('No events available')
    ).toBeInTheDocument()
  })

  it('adds additional seats to an event', async () => {
    addSeats.mockResolvedValue({
      ...event,
      seats_available: 150
    })

    render(<AdminDashboard />)

    await userEvent.click(
      await screen.findByRole('button', {
        name: 'Add seats to Music Festival'
      })
    )

    await userEvent.type(
      screen.getByLabelText('Additional seats'),
      '50'
    )

    getEvents.mockResolvedValue([
      { ...event, seats_available: 150 }
    ])

    await userEvent.click(
      screen.getByRole('button', {
        name: 'Confirm additional seats'
      })
    )

    expect(addSeats).toHaveBeenCalledWith(1, 50)

    expect(
      await screen.findByText('150 seats')
    ).toBeInTheDocument()
  })
})