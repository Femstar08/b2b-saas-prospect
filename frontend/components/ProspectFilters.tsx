'use client'

interface ProspectFiltersProps {
  filters: {
    minScore: number
    maxScore: number
    platform: string
    country: string
    roleTag: string
    relationshipTag: string
    sortBy: string
    sortOrder: 'asc' | 'desc'
  }
  onFilterChange: (filters: any) => void
}

const ROLE_TAGS = [
  'founder', 'technical_builder', 'marketer_with_audience',
  'general_entrepreneur', 'investor', 'operator', 'community_builder'
]

const RELATIONSHIP_TAGS = [
  'competitor_candidate', 'collaborator_candidate', 'helper_expert',
  'ally_candidate', 'investor_candidate', 'investee_candidate',
  'mentor_candidate', 'mentee_candidate'
]

export default function ProspectFilters({ filters, onFilterChange }: ProspectFiltersProps) {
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

        {/* Platform Filter */}
        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Platform
          </label>
          <select
            value={filters.platform}
            onChange={(e) => updateFilter('platform', e.target.value)}
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          >
            <option value="">All Platforms</option>
            <option value="reddit">Reddit</option>
            <option value="x">X/Twitter</option>
            <option value="youtube">YouTube</option>
            <option value="linkedin">LinkedIn</option>
            <option value="medium">Medium</option>
            <option value="quora">Quora</option>
            <option value="web">Web</option>
          </select>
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
            <option value="overall_score">Overall Score</option>
            <option value="intent_score">Intent Score</option>
            <option value="openness_score">Openness Score</option>
            <option value="created_at">Date</option>
          </select>
        </div>
      </div>

      {/* Additional Filters */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Country
          </label>
          <input
            type="text"
            value={filters.country}
            onChange={(e) => updateFilter('country', e.target.value)}
            placeholder="Filter by country"
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Role Tag
          </label>
          <select
            value={filters.roleTag}
            onChange={(e) => updateFilter('roleTag', e.target.value)}
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          >
            <option value="">All Roles</option>
            {ROLE_TAGS.map(tag => (
              <option key={tag} value={tag}>{tag}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
            Relationship Tag
          </label>
          <select
            value={filters.relationshipTag}
            onChange={(e) => updateFilter('relationshipTag', e.target.value)}
            className="w-full px-3 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 dark:bg-gray-600 dark:border-gray-500 dark:text-white"
          >
            <option value="">All Relationships</option>
            {RELATIONSHIP_TAGS.map(tag => (
              <option key={tag} value={tag}>{tag}</option>
            ))}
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

