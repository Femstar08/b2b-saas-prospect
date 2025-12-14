-- ProspectMatcherUK: prospect_profiles table schema
-- Run this migration in your Supabase SQL editor after 001_initial_schema.sql

CREATE TABLE IF NOT EXISTS prospect_profiles (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    
    -- Profile identification
    name TEXT,
    username TEXT,
    profile_url TEXT NOT NULL,
    platform TEXT NOT NULL CHECK (platform IN ('linkedin', 'x', 'twitter', 'youtube', 'reddit', 'medium', 'quora', 'web')),
    
    -- Basic information
    location TEXT,
    headline TEXT,
    bio TEXT,
    company_name TEXT,
    company_size_hints TEXT,
    
    -- Engagement metrics
    followers_count INTEGER DEFAULT 0,
    subscribers_count INTEGER DEFAULT 0,
    karma_score INTEGER DEFAULT 0,
    account_age_days INTEGER,
    
    -- Classification fields
    role_tags JSONB DEFAULT '[]'::jsonb,
    relationship_tags JSONB DEFAULT '[]'::jsonb,
    wealth_tier TEXT CHECK (wealth_tier IN ('high_net_worth', 'upper_mid', 'early_stage_or_emerging', 'unknown')),
    potential_tier TEXT CHECK (potential_tier IN ('high_potential', 'medium_potential', 'low_potential')),
    
    -- Scoring fields
    business_alignment_score NUMERIC(5, 2),
    technical_synergy_score NUMERIC(5, 2),
    audience_score NUMERIC(5, 2),
    wealth_potential_score NUMERIC(5, 2),
    openness_score NUMERIC(5, 2),
    openness_tag TEXT CHECK (openness_tag IN ('open', 'neutral', 'closed', 'unknown')),
    question_quality_score NUMERIC(5, 2),
    intent_score NUMERIC(5, 2),
    decision_stage_score NUMERIC(5, 2),
    help_seeking_score NUMERIC(5, 2),
    overall_score NUMERIC(5, 2),
    
    -- Content fields
    recent_content_sample JSONB DEFAULT '[]'::jsonb,
    topics_detected JSONB DEFAULT '[]'::jsonb,
    
    -- Metadata
    data_source_run_id TEXT,
    country_filter TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Unique constraint for deduplication
    CONSTRAINT unique_platform_profile UNIQUE (platform, profile_url)
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_prospects_platform ON prospect_profiles(platform);
CREATE INDEX IF NOT EXISTS idx_prospects_profile_url ON prospect_profiles(profile_url);
CREATE INDEX IF NOT EXISTS idx_prospects_overall_score ON prospect_profiles(overall_score DESC);
CREATE INDEX IF NOT EXISTS idx_prospects_country ON prospect_profiles(country_filter);
CREATE INDEX IF NOT EXISTS idx_prospects_created_at ON prospect_profiles(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_prospects_platform_url ON prospect_profiles(platform, profile_url);

-- Indexes for JSONB fields (GIN indexes for array searches)
CREATE INDEX IF NOT EXISTS idx_prospects_role_tags ON prospect_profiles USING GIN (role_tags);
CREATE INDEX IF NOT EXISTS idx_prospects_relationship_tags ON prospect_profiles USING GIN (relationship_tags);
CREATE INDEX IF NOT EXISTS idx_prospects_topics ON prospect_profiles USING GIN (topics_detected);

-- Indexes for filtering by tags
CREATE INDEX IF NOT EXISTS idx_prospects_wealth_tier ON prospect_profiles(wealth_tier);
CREATE INDEX IF NOT EXISTS idx_prospects_potential_tier ON prospect_profiles(potential_tier);
CREATE INDEX IF NOT EXISTS idx_prospects_openness_tag ON prospect_profiles(openness_tag);

-- Indexes for scoring filters
CREATE INDEX IF NOT EXISTS idx_prospects_intent_score ON prospect_profiles(intent_score DESC);
CREATE INDEX IF NOT EXISTS idx_prospects_decision_stage ON prospect_profiles(decision_stage_score DESC);

-- Create updated_at trigger (reuse existing function)
CREATE TRIGGER update_prospects_updated_at BEFORE UPDATE ON prospect_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Add comments for documentation
COMMENT ON TABLE prospect_profiles IS 'Stores prospect profiles discovered across multiple platforms with classifications and scores';
COMMENT ON COLUMN prospect_profiles.role_tags IS 'JSON array of role classifications: founder, technical_builder, marketer_with_audience, general_entrepreneur, investor, operator, community_builder';
COMMENT ON COLUMN prospect_profiles.relationship_tags IS 'JSON array of relationship classifications: competitor_candidate, collaborator_candidate, helper_expert, ally_candidate, investor_candidate, investee_candidate, mentor_candidate, mentee_candidate';
COMMENT ON COLUMN prospect_profiles.recent_content_sample IS 'JSON array of recent posts/comments with dates';
COMMENT ON COLUMN prospect_profiles.topics_detected IS 'JSON array of detected topics: AI, automation, Supabase, Firebase, app building, consulting, accounting, property, personal branding, content creation, coaching, career support';
COMMENT ON COLUMN prospect_profiles.overall_score IS 'Weighted composite score (0-100) combining all sub-scores';
COMMENT ON COLUMN prospect_profiles.decision_stage_score IS 'Decision stage: research (30), comparison (60), ready to act (90), actively seeking professional (100)';

