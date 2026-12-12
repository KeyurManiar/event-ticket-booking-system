import { describe, it, expect, vi, beforeEach } from 'vitest'
import api from '../api/client'

import {
  getEvents,
  searchEvents,
  bookTickets
} from '../api/events'

vi.mock('../api/client')

beforeEach(() => {
  vi.resetAllMocks()
})

describe('Event API', () => {
  it('fetches upcoming events', async () => {
    const events = [
      { id: 1, name: 'Music Festival' }
    ]

    api.get.mockResolvedValue({ data: events })

    expect(await getEvents()).toEqual(events)
    expect(api.get).toHaveBeenCalledWith('/events')
  })

  it('searches events using filters', async () => {
    const filters = {
      name: 'Music',
      category: 'Concert',
      min_price: 100,
      max_price: 1000
    }

    api.get.mockResolvedValue({ data: [] })

    await searchEvents(filters)

    expect(api.get).toHaveBeenCalledWith(
      '/events/search',
      { params: filters }
    )
  })

  it('excludes empty search filters', async () => {
    api.get.mockResolvedValue({ data: [] })

    await searchEvents({
      name: '',
      category: 'Sports',
      min_price: 0,
      max_price: ''
    })

    expect(api.get).toHaveBeenCalledWith(
      '/events/search',
      {
        params: {
          category: 'Sports',
          min_price: 0
        }
      }
    )
  })

  it('books tickets for an event', async () => {
    const booking = {
      id: 1,
      tickets: 2,
      status: 'confirmed'
    }

    api.post.mockResolvedValue({ data: booking })

    expect(await bookTickets(5, 2)).toEqual(booking)

    expect(api.post).toHaveBeenCalledWith(
      '/events/5/book',
      { tickets: 2 }
    )
  })
})