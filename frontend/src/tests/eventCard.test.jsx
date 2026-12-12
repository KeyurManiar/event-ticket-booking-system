import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import EventCard from '../components/EventCard.jsx'

const event = {
  id: 1,
  event_code: 'EVT001',
  name: 'Music Festival',
  venue: 'Mumbai Arena',
  category: 'Music',
  event_datetime: '2099-12-25T18:00:00Z',
  ticket_price: '500.00',
  seats_available: 20
}

describe('EventCard', () => {
  it('displays event information', () => {
    render(<EventCard event={event} onBook={vi.fn()} />)

    expect(screen.getByText('Music Festival')).toBeInTheDocument()
    expect(screen.getByText('Mumbai Arena')).toBeInTheDocument()
    expect(screen.getByText('20 seats available')).toBeInTheDocument()
  })

  it('disables booking for sold-out events', () => {
    render(
      <EventCard
        event={{ ...event, seats_available: 0 }}
        onBook={vi.fn()}
      />
    )

    expect(
      screen.getByRole('button', { name: 'Sold out' })
    ).toBeDisabled()
  })

  it('disables booking for past events', () => {
    render(
      <EventCard
        event={{
          ...event,
          event_datetime: '2000-01-01T10:00:00Z'
        }}
        onBook={vi.fn()}
      />
    )

    expect(
      screen.getByRole('button', { name: 'Event ended' })
    ).toBeDisabled()
  })

  it('passes the selected event to the booking handler', async () => {
    const onBook = vi.fn()

    render(<EventCard event={event} onBook={onBook} />)

    await userEvent.click(
      screen.getByRole('button', { name: 'Book tickets' })
    )

    expect(onBook).toHaveBeenCalledWith(event)
  })
})