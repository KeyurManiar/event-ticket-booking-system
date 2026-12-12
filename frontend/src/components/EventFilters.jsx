import { Search, RotateCcw } from 'lucide-react'

export default function EventFilters({
  filters,
  onChange,
  onSearch,
  onReset,
  loading
}) {
  const fields = [
    { name: 'name', label: 'Event name', placeholder: 'Search events' },
    { name: 'venue', label: 'Venue', placeholder: 'Search venue' },
    { name: 'category', label: 'Category', placeholder: 'Music, Sports...' },
    { name: 'start_date', label: 'From date', type: 'date' },
    { name: 'end_date', label: 'To date', type: 'date' },
    { name: 'min_price', label: 'Minimum price', type: 'number' },
    { name: 'max_price', label: 'Maximum price', type: 'number' }
  ]

  return (
    <form
      onSubmit={e => {
        e.preventDefault()
        onSearch()
      }}
      className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm"
    >
      <h2 className="font-bold text-lg mb-4">
        Find your event
      </h2>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">

        {fields.map(field => (
          <div key={field.name}>
            <label
              htmlFor={field.name}
              className="block text-sm font-medium text-slate-600 mb-2"
            >
              {field.label}
            </label>

            <input
              id={field.name}
              type={field.type || 'text'}
              placeholder={field.placeholder}
              min={field.type === 'number' ? 0 : undefined}
              step={field.type === 'number' ? '0.01' : undefined}
              value={filters[field.name]}
              onChange={e => onChange(field.name, e.target.value)}
              className="w-full border border-slate-300 rounded-lg
                px-3 py-2.5 outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
        ))}

        <div className="flex items-end gap-2">

          <button
            type="submit"
            disabled={loading}
            className="flex-1 bg-indigo-600 text-white rounded-lg
              py-2.5 flex items-center justify-center gap-2
              font-medium disabled:opacity-50"
          >
            <Search size={18} />
            Search
          </button>

          <button
            type="button"
            aria-label="Reset filters"
            disabled={loading}
            onClick={onReset}
            className="border border-slate-300 rounded-lg p-3"
          >
            <RotateCcw size={18} />
          </button>

        </div>
      </div>
    </form>
  )
}