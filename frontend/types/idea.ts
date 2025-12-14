export interface Idea {
  id?: string
  idea_title: string
  idea_description: string
  score_total?: number
  reddit_title: string
  reddit_subreddit: string
  created_at?: string
  // Additional fields for detail view
  target_audience?: string
  core_value_proposition?: string
  context_summary?: string
  key_insights?: string[]
  score_novelty?: number
  score_demand_signal?: number
  score_feasibility?: number
  score_competition?: number
  score_monetisability?: number
  score_b2b_fit?: number
  explanation?: string
  reddit_url?: string
  reddit_permalink?: string
}

