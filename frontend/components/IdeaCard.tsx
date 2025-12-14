'use client'

import { Idea } from '../types/idea'
import { format } from 'date-fns'

interface IdeaCardProps {
  idea: Idea
}

export default function IdeaCard({ idea }: IdeaCardProps) {
  const scoreColor = (score?: number) => {
    if (!score) return 'bg-gray-400'
    if (score >= 70) return 'bg-green-500'
    if (score >= 50) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  const score = idea.score_total || 0

  return (
    <div className="border border-gray-200 dark:border-gray-700 rounded-lg p-6 hover:shadow-lg transition-shadow bg-white dark:bg-gray-800">
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            {idea.idea_title}
          </h3>
          <p className="text-sm text-gray-600 dark:text-gray-400 mb-3 line-clamp-2">
            {idea.idea_description}
          </p>
        </div>
        <div className="ml-4 text-right">
          <div className={`inline-flex items-center justify-center w-16 h-16 rounded-full ${scoreColor(score)} text-white font-bold text-lg`}>
            {score.toFixed(0)}
          </div>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Score</p>
        </div>
      </div>

      <div className="flex items-center justify-between text-sm text-gray-500 dark:text-gray-400">
        <div className="flex items-center gap-4">
          <span className="font-medium">r/{idea.reddit_subreddit}</span>
          {idea.created_at && (
            <span>{format(new Date(idea.created_at), 'MMM d, yyyy')}</span>
          )}
        </div>
        {idea.reddit_permalink && (
          <a
            href={`https://reddit.com${idea.reddit_permalink}`}
            target="_blank"
            rel="noopener noreferrer"
            className="text-primary-600 hover:text-primary-700 dark:text-primary-400"
          >
            View Post →
          </a>
        )}
      </div>

      {/* Score Breakdown (if available) */}
      {(idea.score_novelty || idea.score_demand_signal) && (
        <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
          <div className="grid grid-cols-3 gap-2 text-xs">
            <div>
              <span className="text-gray-500 dark:text-gray-400">Novelty:</span>
              <span className="ml-1 font-medium">{idea.score_novelty?.toFixed(0) || 'N/A'}</span>
            </div>
            <div>
              <span className="text-gray-500 dark:text-gray-400">Demand:</span>
              <span className="ml-1 font-medium">{idea.score_demand_signal?.toFixed(0) || 'N/A'}</span>
            </div>
            <div>
              <span className="text-gray-500 dark:text-gray-400">B2B Fit:</span>
              <span className="ml-1 font-medium">{idea.score_b2b_fit?.toFixed(0) || 'N/A'}</span>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

