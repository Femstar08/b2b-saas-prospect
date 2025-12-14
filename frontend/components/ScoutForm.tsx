'use client'

import { useState } from 'react'

interface ScoutFormProps {
  onScout: (subreddits: string[], limit: number) => void
  loading: boolean
}

export default function ScoutForm({ onScout, loading }: ScoutFormProps) {
  const [subreddits, setSubreddits] = useState('entrepreneur, SaaS, startups, smallbusiness')
  const [limit, setLimit] = useState(10)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const subredditList = subreddits
      .split(',')
      .map(s => s.trim().replace(/^r\//, ''))
      .filter(s => s.length > 0)
    
    if (subredditList.length === 0) {
      alert('Please enter at least one subreddit')
      return
    }

    onScout(subredditList, limit)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Subreddits (comma-separated)
        </label>
        <input
          type="text"
          value={subreddits}
          onChange={(e) => setSubreddits(e.target.value)}
          placeholder="entrepreneur, SaaS, startups"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          disabled={loading}
        />
        <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">
          Enter subreddit names without r/ prefix
        </p>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Posts per Subreddit
        </label>
        <input
          type="number"
          value={limit}
          onChange={(e) => setLimit(parseInt(e.target.value) || 10)}
          min="1"
          max="50"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          disabled={loading}
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium"
      >
        {loading ? 'Scouting...' : '🚀 Scout Ideas'}
      </button>
    </form>
  )
}

