'use client'

interface FilterBarProps {
  filters: {
    minScore: number
    maxScore: number
    subreddit: string
    sortBy: string
    sortOrder: 'asc' | 'desc'
  }
  onFilterChange: (filters: any) => void
}

export default function FilterBar({ filters, onFilterChange }: FilterBarProps) {
  const updateFilter = (key: string, value: any) => {
    onFilterChange({ ...filters, [key]: value })
  }

  return (
    <div className="mb-6 p-4 bg-gray-50 dark:bg-gray-700 rounded-lg space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Score Range */}
        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Min Score
          </label>
          <input
            type="number"
            value={filters.minScore}
            onChange={(e) => updateFilter('minScore', parseInt(e.target.value) || 0)}
            min="0"
            max="100"
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Max Score
          </label>
          <input
            type="number"
            value={filters.maxScore}
            onChange={(e) => updateFilter('maxScore', parseInt(e.target.value) || 100)}
            min="0"
            max="100"
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          />
        </div>

        {/* Subreddit Filter */}
        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Subreddit
          </label>
          <input
            type="text"
            value={filters.subreddit}
            onChange={(e) => updateFilter('subreddit', e.target.value)}
            placeholder="Filter by subreddit"
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          />
        </div>

        {/* Sort By */}
        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Sort By
          </label>
          <select
            value={filters.sortBy}
            onChange={(e) => updateFilter('sortBy', e.target.value)}
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          >
            <option value="score_total">Total Score</option>
            <option value="created_at">Date</option>
            <option value="idea_title">Title</option>
            <option value="reddit_subreddit">Subreddit</option>
          </select>
        </div>
      </div>

      {/* Sort Order */}
      <div className="flex items-center gap-4">
        <label className="text-xs font-medium text-gray-700 dark:text-gray-300">
          Order:
        </label>
        <button
          onClick={() => updateFilter('sortOrder', filters.sortOrder === 'asc' ? 'desc' : 'asc')}
          className="px-3 py-1 text-sm bg-gray-200 dark:bg-gray-600 rounded hover:bg-gray-300 dark:hover:bg-gray-500"
        >
          {filters.sortOrder === 'asc' ? '↑ Ascending' : '↓ Descending'}
        </button>
      </div>
    </div>
  )
}

