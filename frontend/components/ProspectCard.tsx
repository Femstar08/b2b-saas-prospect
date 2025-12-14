'use client'

import { Prospect } from '../types/prospect'

interface ProspectCardProps {
  prospect: Prospect
}

export default function ProspectCard({ prospect }: ProspectCardProps) {
  const score = prospect.overall_score || 0
  const scoreColor = score >= 70 ? 'bg-green-500' : score >= 50 ? 'bg-yellow-500' : 'bg-red-500'

  return (
    <div className="border border-gray-200 dark:border-gray-700 rounded-lg p-6 hover:shadow-lg transition-shadow bg-white dark:bg-gray-800">
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
              {prospect.name || prospect.username || 'Unknown'}
            </h3>
            <span className="text-xs px-2 py-1 bg-gray-200 dark:bg-gray-700 rounded text-gray-600 dark:text-gray-400">
              {prospect.platform}
            </span>
          </div>
          {prospect.headline && (
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
              {prospect.headline}
            </p>
          )}
          {prospect.bio && (
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-3 line-clamp-2">
              {prospect.bio}
            </p>
          )}
        </div>
        <div className="ml-4 text-right">
          <div className={`inline-flex items-center justify-center w-16 h-16 rounded-full ${scoreColor} text-white font-bold text-lg`}>
            {score.toFixed(0)}
          </div>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Score</p>
        </div>
      </div>

      {/* Tags */}
      <div className="flex flex-wrap gap-2 mb-4">
        {/* Display tags from tags array if available, otherwise fall back to role/relationship tags */}
        {prospect.tags && prospect.tags.length > 0 ? (
          prospect.tags.map((tagObj: any, idx: number) => {
            const tag = tagObj.prospect_tags || tagObj
            const tagName = tag.name || tag
            const category = tag.category || 'classification'
            
            // Color coding by category
            let bgColor = 'bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200'
            if (category === 'discovery_source') {
              bgColor = 'bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200'
            } else if (category === 'discovery_method') {
              bgColor = 'bg-yellow-100 dark:bg-yellow-900 text-yellow-800 dark:text-yellow-200'
            } else if (category === 'classification') {
              bgColor = 'bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200'
            } else if (category === 'intent_signal') {
              bgColor = 'bg-red-100 dark:bg-red-900 text-red-800 dark:text-red-200'
            }
            
            return (
              <span
                key={idx}
                className={`text-xs px-2 py-1 ${bgColor} rounded`}
                title={tag.description || category}
              >
                {tagName}
              </span>
            )
          })
        ) : (
          <>
            {prospect.role_tags?.map((tag, idx) => (
              <span
                key={idx}
                className="text-xs px-2 py-1 bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 rounded"
              >
                {tag}
              </span>
            ))}
            {prospect.relationship_tags?.map((tag, idx) => (
              <span
                key={idx}
                className="text-xs px-2 py-1 bg-purple-100 dark:bg-purple-900 text-purple-800 dark:text-purple-200 rounded"
              >
                {tag}
              </span>
            ))}
          </>
        )}
      </div>

      {/* Score Breakdown */}
      <div className="grid grid-cols-3 gap-2 text-xs mb-4 pt-4 border-t border-gray-200 dark:border-gray-700">
        <div>
          <span className="text-gray-500 dark:text-gray-400">Intent:</span>
          <span className="ml-1 font-medium">{prospect.intent_score?.toFixed(0) || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-500 dark:text-gray-400">Openness:</span>
          <span className="ml-1 font-medium">{prospect.openness_score?.toFixed(0) || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-500 dark:text-gray-400">Audience:</span>
          <span className="ml-1 font-medium">{prospect.audience_score?.toFixed(0) || 'N/A'}</span>
        </div>
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between text-sm text-gray-500 dark:text-gray-400">
        <div className="flex items-center gap-4">
          {prospect.location && <span>{prospect.location}</span>}
          {prospect.followers_count && (
            <span>{prospect.followers_count.toLocaleString()} followers</span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {!prospect.converted_to_lead_id && (
            <button
              onClick={() => {
                // Convert to lead - will be handled by parent component
                if (window.confirm('Convert this prospect to a lead?')) {
                  // Trigger conversion via API
                  fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/prospects/${prospect.id}/convert-to-lead`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                  })
                    .then(res => res.json())
                    .then(data => {
                      if (data.success) {
                        alert(`Prospect converted to lead! Lead ID: ${data.lead_id}`)
                        window.location.reload()
                      } else {
                        alert('Failed to convert prospect to lead')
                      }
                    })
                    .catch(err => {
                      console.error('Error converting prospect:', err)
                      alert('Error converting prospect to lead')
                    })
                }
              }}
              className="px-3 py-1 bg-primary-600 text-white rounded hover:bg-primary-700 text-xs"
            >
              Convert to Lead
            </button>
          )}
          {prospect.converted_to_lead_id && (
            <span className="text-xs text-green-600 dark:text-green-400">
              ✓ Converted
            </span>
          )}
          <a
            href={prospect.profile_url || prospect.pm_profile_url}
            target="_blank"
            rel="noopener noreferrer"
            className="text-primary-600 hover:text-primary-700 dark:text-primary-400"
          >
            View Profile →
          </a>
        </div>
      </div>
    </div>
  )
}

