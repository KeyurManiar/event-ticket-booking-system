import { describe, it, expect, vi, beforeEach } from 'vitest'
import api from '../api/client'

import {
  createEvent,
  updateEvent,
  deleteEvent,
  addSeats
} from '../api/admin'

vi.mock('../api/client')

beforeEach(() => {
  vi.resetAllMocks()
})

const event = {
  event_code: 'EVT001',
  name: 'Music Festival',
  venue: 'Mumbai Arena',
  category: 'Music',
  event_datetime: '2099-12-25T18:00:00Z',
  ticket_price: 500,
  seats_available: 100
}

describe('Administrator API', () => {
  it('creates a new event', async () => {
    api.post.mockResolvedValue({
      data: { id: 1, ...event }
    })

    expect(await createEvent(event)).toEqual({
      id: 1,
      ...event
    })

    expect(api.post).toHaveBeenCalledWith(
      '/events',
      event
    )
  })

  it('updates an existing event', async () => {
    const updatedEvent = {
      ...event,
      name: 'Updated Music Festival'
    }

    delete updatedEvent.seats_available

    api.put.mockResolvedValue({
      data: { id: 1, ...updatedEvent }
    })

    expect(await updateEvent(1, updatedEvent)).toEqual({
      id: 1,
      ...updatedEvent
    })

    expect(api.put).toHaveBeenCalledWith(
      '/events/1',
      updatedEvent
    )
  })

  it('deletes an event', async () => {
    api.delete.mockResolvedValue({
      status: 204
    })

    await deleteEvent(1)

    expect(api.delete).toHaveBeenCalledWith(
      '/events/1'
    )
  })

  it('adds seats to an existing event', async () => {
    api.post.mockResolvedValue({
      data: {
        id: 1,
        seats_available: 150
      }
    })

    expect(await addSeats(1, 50)).toEqual({
      id: 1,
      seats_available: 150
    })

    expect(api.post).toHaveBeenCalledWith(
      '/events/1/add-seats',
      { seats: 50 }
    )
  })
})