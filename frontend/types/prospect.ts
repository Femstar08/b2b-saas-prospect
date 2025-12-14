export interface Prospect {
  id?: string
  name?: string
  username?: string
  profile_url: string
  platform: string
  location?: string
  headline?: string
  bio?: string
  company_name?: string
  followers_count?: number
  subscribers_count?: number
  role_tags?: string[]
  relationship_tags?: string[]
  wealth_tier?: string
  potential_tier?: string
  business_alignment_score?: number
  technical_synergy_score?: number
  audience_score?: number
  wealth_potential_score?: number
  openness_score?: number
  openness_tag?: string
  question_quality_score?: number
  intent_score?: number
  decision_stage_score?: number
  help_seeking_score?: number
  overall_score?: number
  topics_detected?: string[]
  recent_content_sample?: Array<{
    text: string
    date?: string
    url?: string
    engagement?: number
  }>
  created_at?: string
}

