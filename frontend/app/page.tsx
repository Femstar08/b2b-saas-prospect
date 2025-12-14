'use client'

import { useState, useEffect } from 'react'
import IdeaCard from '../components/IdeaCard'
import ScoutForm from '../components/ScoutForm'
import FilterBar from '../components/FilterBar'
import { Idea } from '../types/idea'

export default function Home() {
  const [ideas, setIdeas] = useState<Idea[]>([])
  const [filteredIdeas, setFilteredIdeas] = useState<Idea[]>([])
  const [loading, setLoading] = useState(false)
  const [scouting, setScouting] = useState(false)
  const [filters, setFilters] = useState({
    minScore: 0,
    maxScore: 100,
    subreddit: '',
    sortBy: 'score_total',
    sortOrder: 'desc' as 'asc' | 'desc'
  })

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

  // Fetch ideas on mount
  useEffect(() => {
    fetchIdeas()
  }, [])

  // Apply filters when ideas or filters change
  useEffect(() => {
    applyFilters()
  }, [ideas, filters])

  const fetchIdeas = async () => {
    setLoading(true)
    try {
      const response = await fetch(`${API_URL}/api/ideas?limit=100`)
      if (response.ok) {
        const data = await response.json()
        setIdeas(data)
      }
    } catch (error) {
      console.error('Error fetching ideas:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleScout = async (subreddits: string[], limit: number) => {
    setScouting(true)
    try {
      const response = await fetch(`${API_URL}/api/scout`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          subreddits,
          limit,
          sort: 'hot',
          time_filter: 'week'
        }),
      })

      if (response.ok) {
        const data = await response.json()
        alert(`Scouting started! Processing ${data.ideas_processed} posts. Check back in a few minutes.`)
        // Refresh ideas after a delay
        setTimeout(() => {
          fetchIdeas()
        }, 5000)
      }
    } catch (error) {
      console.error('Error starting scout:', error)
      alert('Error starting scout. Please try again.')
    } finally {
      setScouting(false)
    }
  }

  const applyFilters = () => {
    let filtered = [...ideas]

    // Score filter
    filtered = filtered.filter(idea => {
      const score = idea.score_total || 0
      return score >= filters.minScore && score <= filters.maxScore
    })

    // Subreddit filter
    if (filters.subreddit) {
      filtered = filtered.filter(idea =>
        idea.reddit_subreddit.toLowerCase().includes(filters.subreddit.toLowerCase())
      )
    }

    // Sort
    filtered.sort((a, b) => {
      let aVal: any = a[filters.sortBy as keyof Idea]
      let bVal: any = b[filters.sortBy as keyof Idea]

      // Handle null/undefined
      if (aVal == null) aVal = 0
      if (bVal == null) bVal = 0

      if (filters.sortOrder === 'asc') {
        return aVal > bVal ? 1 : -1
      } else {
        return aVal < bVal ? 1 : -1
      }
    })

    setFilteredIdeas(filtered)
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-8">
        <header className="mb-8">
          <div>
            <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
              Ideas Scout
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Discover and score B2B SaaS ideas from Reddit discussions
            </p>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column: Scout Form */}
          <div className="lg:col-span-1">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6 mb-6">
              <h2 className="text-xl font-semibold mb-4 text-gray-900 dark:text-white">
                Scout Ideas
              </h2>
              <ScoutForm onScout={handleScout} loading={scouting} />
            </div>
          </div>

          {/* Right Column: Ideas List */}
          <div className="lg:col-span-2">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                  Discovered Ideas ({filteredIdeas.length})
                </h2>
                <button
                  onClick={fetchIdeas}
                  disabled={loading}
                  className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50"
                >
                  {loading ? 'Loading...' : 'Refresh'}
                </button>
              </div>

              <FilterBar filters={filters} onFilterChange={setFilters} />

              {loading ? (
                <div className="text-center py-12 text-gray-500">
                  Loading ideas...
                </div>
              ) : filteredIdeas.length === 0 ? (
                <div className="text-center py-12 text-gray-500">
                  No ideas found. Start scouting to discover ideas!
                </div>
              ) : (
                <div className="space-y-4">
                  {filteredIdeas.map((idea) => (
                    <IdeaCard key={idea.id} idea={idea} />
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}

