import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'

import EventForm from '../components/EventForm.jsx'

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

describe('EventForm', () => {
  it('displays event creation fields', () => {
    render(
      <EventForm onSubmit={vi.fn()} onClose={vi.fn()} />
    )

    expect(screen.getByLabelText('Event code')).toBeInTheDocument()
    expect(screen.getByLabelText('Event name')).toBeInTheDocument()
    expect(screen.getByLabelText('Available seats')).toBeInTheDocument()
  })

  it('prefills existing event details when editing', () => {
    render(
      <EventForm
        event={event}
        onSubmit={vi.fn()}
        onClose={vi.fn()}
      />
    )

    expect(screen.getByLabelText('Event name'))
      .toHaveValue('Music Festival')

    expect(screen.getByLabelText('Venue'))
      .toHaveValue('Mumbai Arena')
  })

  it('does not allow direct seat editing', () => {
    render(
      <EventForm
        event={event}
        onSubmit={vi.fn()}
        onClose={vi.fn()}
      />
    )

    expect(
      screen.queryByLabelText('Available seats')
    ).not.toBeInTheDocument()
  })

  it('submits updated event details', async () => {
    const onSubmit = vi.fn().mockResolvedValue({})

    render(
      <EventForm
        event={event}
        onSubmit={onSubmit}
        onClose={vi.fn()}
      />
    )

    const name = screen.getByLabelText('Event name')

    await userEvent.clear(name)
    await userEvent.type(name, 'Updated Festival')

    await userEvent.click(
      screen.getByRole('button', { name: 'Save changes' })
    )

    expect(onSubmit).toHaveBeenCalledWith(
      expect.objectContaining({
        name: 'Updated Festival',
        event_code: 'EVT001'
      })
    )

    expect(onSubmit.mock.calls[0][0])
      .not.toHaveProperty('seats_available')
  })

  it('closes the form when cancel is clicked', async () => {
    const onClose = vi.fn()

    render(
      <EventForm onSubmit={vi.fn()} onClose={onClose} />
    )

    await userEvent.click(
      screen.getByRole('button', { name: 'Cancel' })
    )

    expect(onClose).toHaveBeenCalledOnce()
  })
})