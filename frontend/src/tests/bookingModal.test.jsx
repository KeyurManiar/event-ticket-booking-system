import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import BookingModal from '../components/BookingModal.jsx'

const event = {
  id: 1,
  name: 'Music Festival',
  ticket_price: '500.00',
  seats_available: 5,
  event_datetime: '2099-12-25T18:00:00Z'
}

describe('BookingModal', () => {
  it('displays the selected event', () => {
    render(
      <BookingModal
        event={event}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
      />
    )

    expect(screen.getByText('Music Festival')).toBeInTheDocument()
  })

  it('increases ticket quantity', async () => {
    render(
      <BookingModal
        event={event}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
      />
    )

    await userEvent.click(
      screen.getByRole('button', { name: 'Increase tickets' })
    )

    expect(screen.getByLabelText('Ticket quantity')).toHaveTextContent('2')
  })

  it('prevents quantity exceeding available seats', async () => {
    render(
      <BookingModal
        event={{ ...event, seats_available: 1 }}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
      />
    )

    expect(
      screen.getByRole('button', { name: 'Increase tickets' })
    ).toBeDisabled()
  })

  it('submits the selected ticket quantity', async () => {
    const onConfirm = vi.fn().mockResolvedValue(undefined)

    render(
      <BookingModal
        event={event}
        onClose={vi.fn()}
        onConfirm={onConfirm}
      />
    )

    await userEvent.click(
      screen.getByRole('button', { name: 'Increase tickets' })
    )

    await userEvent.click(
      screen.getByRole('button', { name: 'Confirm booking' })
    )

    expect(onConfirm).toHaveBeenCalledWith(2)
  })

  it('prevents quantity below one', () => {
    render(
      <BookingModal
        event={event}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
      />
    )

    expect(
      screen.getByRole('button', { name: 'Decrease tickets' })
    ).toBeDisabled()
  })
})