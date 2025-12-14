'use client'

import { useState, useEffect } from 'react'
import ProspectCard from '../../components/ProspectCard'
import ProspectSearchForm from '../../components/ProspectSearchForm'
import ProspectFilters from '../../components/ProspectFilters'
import { Prospect } from '../../types/prospect'

export default function ProspectsPage() {
  const [prospects, setProspects] = useState<Prospect[]>([])
  const [filteredProspects, setFilteredProspects] = useState<Prospect[]>([])
  const [loading, setLoading] = useState(false)
  const [searching, setSearching] = useState(false)
  const [filters, setFilters] = useState({
    minScore: 0,
    maxScore: 100,
    platform: '',
    country: '',
    roleTag: '',
    relationshipTag: '',
    sortBy: 'overall_score',
    sortOrder: 'desc' as 'asc' | 'desc'
  })

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

  // Fetch prospects on mount
  useEffect(() => {
    fetchProspects()
  }, [])

  // Apply filters when prospects or filters change
  useEffect(() => {
    applyFilters()
  }, [prospects, filters])

  const fetchProspects = async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams({
        limit: '100',
        order_by: filters.sortBy,
        ascending: filters.sortOrder === 'asc' ? 'true' : 'false'
      })
      
      if (filters.minScore > 0) {
        params.append('min_overall_score', filters.minScore.toString())
      }
      if (filters.platform) {
        params.append('platform', filters.platform)
      }
      if (filters.country) {
        params.append('country_filter', filters.country)
      }
      if (filters.roleTag) {
        params.append('role_tag', filters.roleTag)
      }
      if (filters.relationshipTag) {
        params.append('relationship_tag', filters.relationshipTag)
      }

      const response = await fetch(`${API_URL}/api/prospects?${params}`)
      if (response.ok) {
        const data = await response.json()
        setProspects(data)
      }
    } catch (error) {
      console.error('Error fetching prospects:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = async (
    keywords: string[],
    platforms: string[],
    country: string,
    maxResults: number,
    minScore?: number
  ) => {
    setSearching(true)
    try {
      const response = await fetch(`${API_URL}/api/prospects/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          keywords,
          includePlatforms: platforms.length > 0 ? platforms : undefined,
          countryFilter: country || undefined,
          maxResults,
          minOverallScore: minScore,
          onlyNewProfiles: false
        }),
      })

      if (response.ok) {
        const data = await response.json()
        alert(`Search started! Processing prospects. Check back in a few minutes.`)
        // Refresh prospects after a delay
        setTimeout(() => {
          fetchProspects()
        }, 10000)
      }
    } catch (error) {
      console.error('Error starting search:', error)
      alert('Error starting search. Please try again.')
    } finally {
      setSearching(false)
    }
  }

  const applyFilters = () => {
    let filtered = [...prospects]

    // Score filter
    filtered = filtered.filter(prospect => {
      const score = prospect.overall_score || 0
      return score >= filters.minScore && score <= filters.maxScore
    })

    // Platform filter
    if (filters.platform) {
      filtered = filtered.filter(prospect =>
        prospect.platform.toLowerCase() === filters.platform.toLowerCase()
      )
    }

    // Country filter
    if (filters.country) {
      filtered = filtered.filter(prospect =>
        prospect.location?.toLowerCase().includes(filters.country.toLowerCase())
      )
    }

    // Role tag filter
    if (filters.roleTag) {
      filtered = filtered.filter(prospect =>
        prospect.role_tags?.includes(filters.roleTag)
      )
    }

    // Relationship tag filter
    if (filters.relationshipTag) {
      filtered = filtered.filter(prospect =>
        prospect.relationship_tags?.includes(filters.relationshipTag)
      )
    }

    // Sort
    filtered.sort((a, b) => {
      let aVal: any = a[filters.sortBy as keyof Prospect]
      let bVal: any = b[filters.sortBy as keyof Prospect]

      if (aVal == null) aVal = 0
      if (bVal == null) bVal = 0

      if (filters.sortOrder === 'asc') {
        return aVal > bVal ? 1 : -1
      } else {
        return aVal < bVal ? 1 : -1
      }
    })

    setFilteredProspects(filtered)
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-8">
        <header className="mb-8">
          <div>
            <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
              ProspectMatcherUK
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Discover and score prospects across multiple platforms
            </p>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column: Search Form */}
          <div className="lg:col-span-1">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6 mb-6">
              <h2 className="text-xl font-semibold mb-4 text-gray-900 dark:text-white">
                Search Prospects
              </h2>
              <ProspectSearchForm onSearch={handleSearch} loading={searching} />
            </div>
          </div>

          {/* Right Column: Prospects List */}
          <div className="lg:col-span-2">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                  Discovered Prospects ({filteredProspects.length})
                </h2>
                <button
                  onClick={fetchProspects}
                  disabled={loading}
                  className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50"
                >
                  {loading ? 'Loading...' : 'Refresh'}
                </button>
              </div>

              <ProspectFilters filters={filters} onFilterChange={setFilters} />

              {loading ? (
                <div className="text-center py-12 text-gray-500">
                  Loading prospects...
                </div>
              ) : filteredProspects.length === 0 ? (
                <div className="text-center py-12 text-gray-500">
                  No prospects found. Start searching to discover prospects!
                </div>
              ) : (
                <div className="space-y-4">
                  {filteredProspects.map((prospect) => (
                    <ProspectCard key={prospect.id || prospect.profile_url} prospect={prospect} />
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

