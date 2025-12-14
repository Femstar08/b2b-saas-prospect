'use client'

import { useState } from 'react'

interface ProspectSearchFormProps {
  onSearch: (
    keywords: string[],
    platforms: string[],
    country: string,
    maxResults: number,
    minScore?: number
  ) => void
  loading: boolean
}

const PLATFORMS = [
  { value: 'reddit', label: 'Reddit' },
  { value: 'x', label: 'X/Twitter' },
  { value: 'youtube', label: 'YouTube' },
  { value: 'linkedin', label: 'LinkedIn' },
  { value: 'medium', label: 'Medium' },
  { value: 'quora', label: 'Quora' },
  { value: 'web', label: 'Web Search' }
]

export default function ProspectSearchForm({ onSearch, loading }: ProspectSearchFormProps) {
  const [keywords, setKeywords] = useState('property, finance, accounting, budgeting')
  const [selectedPlatforms, setSelectedPlatforms] = useState<string[]>(['reddit', 'x', 'youtube'])
  const [country, setCountry] = useState('UK')
  const [maxResults, setMaxResults] = useState(50)
  const [minScore, setMinScore] = useState<number | undefined>(undefined)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const keywordList = keywords
      .split(',')
      .map(k => k.trim())
      .filter(k => k.length > 0)
    
    if (keywordList.length === 0) {
      alert('Please enter at least one keyword')
      return
    }

    if (selectedPlatforms.length === 0) {
      alert('Please select at least one platform')
      return
    }

    onSearch(keywordList, selectedPlatforms, country, maxResults, minScore)
  }

  const togglePlatform = (platform: string) => {
    setSelectedPlatforms(prev =>
      prev.includes(platform)
        ? prev.filter(p => p !== platform)
        : [...prev, platform]
    )
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Keywords (comma-separated)
        </label>
        <input
          type="text"
          value={keywords}
          onChange={(e) => setKeywords(e.target.value)}
          placeholder="property, finance, accounting"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          disabled={loading}
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Platforms
        </label>
        <div className="grid grid-cols-2 gap-2">
          {PLATFORMS.map(platform => (
            <label key={platform.value} className="flex items-center space-x-2 cursor-pointer">
              <input
                type="checkbox"
                checked={selectedPlatforms.includes(platform.value)}
                onChange={() => togglePlatform(platform.value)}
                disabled={loading}
                className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
              />
              <span className="text-sm text-gray-700 dark:text-gray-300">{platform.label}</span>
            </label>
          ))}
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Country Filter
        </label>
        <input
          type="text"
          value={country}
          onChange={(e) => setCountry(e.target.value)}
          placeholder="UK"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          disabled={loading}
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Max Results
        </label>
        <input
          type="number"
          value={maxResults}
          onChange={(e) => setMaxResults(parseInt(e.target.value) || 50)}
          min="1"
          max="500"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          disabled={loading}
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Min Overall Score (optional)
        </label>
        <input
          type="number"
          value={minScore || ''}
          onChange={(e) => setMinScore(e.target.value ? parseFloat(e.target.value) : undefined)}
          min="0"
          max="100"
          placeholder="0-100"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          disabled={loading}
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium"
      >
        {loading ? 'Searching...' : '🔍 Search Prospects'}
      </button>
    </form>
  )
}

