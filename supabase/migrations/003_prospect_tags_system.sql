-- ProspectMatcherUK: Tags system and bl_crm_prospects integration
-- This migration adds ProspectMatcherUK support to existing bl_crm_prospects table

-- Create prospect_tags table for tag definitions
CREATE TABLE IF NOT EXISTS prospect_tags (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    category TEXT, -- 'discovery_source', 'classification', 'intent_signal', 'discovery_method'
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create junction table for many-to-many relationship
-- Note: bl_crm_prospects.id is TEXT, not UUID, so we use TEXT for prospect_id
CREATE TABLE IF NOT EXISTS bl_crm_prospects_tags (
    prospect_id TEXT NOT NULL,
    tag_id UUID NOT NULL REFERENCES prospect_tags(id) ON DELETE CASCADE,
    added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (prospect_id, tag_id),
    FOREIGN KEY (prospect_id) REFERENCES bl_crm_prospects(id) ON DELETE CASCADE
);

-- Add ProspectMatcherUK columns to bl_crm_prospects (if they don't exist)
-- Using DO block to check and add columns safely
DO $$ 
BEGIN
    -- Profile identification (if not exists)
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_profile_url') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_profile_url TEXT;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_platform') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_platform TEXT CHECK (pm_platform IN ('linkedin', 'x', 'twitter', 'youtube', 'reddit', 'medium', 'quora', 'web'));
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_username') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_username TEXT;
    END IF;
    
    -- Engagement metrics
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_followers_count') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_followers_count INTEGER DEFAULT 0;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_subscribers_count') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_subscribers_count INTEGER DEFAULT 0;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_karma_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_karma_score INTEGER DEFAULT 0;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_account_age_days') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_account_age_days INTEGER;
    END IF;
    
    -- Classification fields (stored as JSONB for flexibility)
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_role_tags') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_role_tags JSONB DEFAULT '[]'::jsonb;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_relationship_tags') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_relationship_tags JSONB DEFAULT '[]'::jsonb;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_wealth_tier') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_wealth_tier TEXT CHECK (pm_wealth_tier IN ('high_net_worth', 'upper_mid', 'early_stage_or_emerging', 'unknown'));
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_potential_tier') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_potential_tier TEXT CHECK (pm_potential_tier IN ('high_potential', 'medium_potential', 'low_potential'));
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_openness_tag') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_openness_tag TEXT CHECK (pm_openness_tag IN ('open', 'neutral', 'closed', 'unknown'));
    END IF;
    
    -- Scoring fields
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_business_alignment_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_business_alignment_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_technical_synergy_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_technical_synergy_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_audience_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_audience_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_wealth_potential_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_wealth_potential_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_openness_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_openness_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_question_quality_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_question_quality_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_intent_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_intent_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_decision_stage_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_decision_stage_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_help_seeking_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_help_seeking_score NUMERIC(5, 2);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_overall_score') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_overall_score NUMERIC(5, 2);
    END IF;
    
    -- Content fields
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_recent_content_sample') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_recent_content_sample JSONB DEFAULT '[]'::jsonb;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_topics_detected') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_topics_detected JSONB DEFAULT '[]'::jsonb;
    END IF;
    
    -- Metadata
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_data_source_run_id') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_data_source_run_id TEXT;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'pm_country_filter') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN pm_country_filter TEXT;
    END IF;
    
    -- Lead conversion tracking
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'converted_to_lead_id') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN converted_to_lead_id UUID;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bl_crm_prospects' AND column_name = 'converted_at') THEN
        ALTER TABLE bl_crm_prospects ADD COLUMN converted_at TIMESTAMP WITH TIME ZONE;
    END IF;
END $$;

-- Create indexes for tags
CREATE INDEX IF NOT EXISTS idx_prospect_tags_name ON prospect_tags(name);
CREATE INDEX IF NOT EXISTS idx_prospect_tags_category ON prospect_tags(category);
CREATE INDEX IF NOT EXISTS idx_prospects_tags_prospect_id ON bl_crm_prospects_tags(prospect_id);
CREATE INDEX IF NOT EXISTS idx_prospects_tags_tag_id ON bl_crm_prospects_tags(tag_id);

-- Create GIN indexes for JSONB fields
CREATE INDEX IF NOT EXISTS idx_crm_prospects_role_tags ON bl_crm_prospects USING GIN (pm_role_tags);
CREATE INDEX IF NOT EXISTS idx_crm_prospects_relationship_tags ON bl_crm_prospects USING GIN (pm_relationship_tags);
CREATE INDEX IF NOT EXISTS idx_crm_prospects_topics ON bl_crm_prospects USING GIN (pm_topics_detected);

-- Create index for overall score
CREATE INDEX IF NOT EXISTS idx_crm_prospects_overall_score ON bl_crm_prospects(pm_overall_score DESC);

-- Create index for platform
CREATE INDEX IF NOT EXISTS idx_crm_prospects_platform ON bl_crm_prospects(pm_platform);

-- Create index for lead conversion
CREATE INDEX IF NOT EXISTS idx_crm_prospects_converted_to_lead ON bl_crm_prospects(converted_to_lead_id) WHERE converted_to_lead_id IS NOT NULL;

-- Insert default tags
INSERT INTO prospect_tags (name, category, description) VALUES
-- Discovery sources
('reddit', 'discovery_source', 'Found on Reddit'),
('twitter', 'discovery_source', 'Found on Twitter/X'),
('x', 'discovery_source', 'Found on X (Twitter)'),
('youtube', 'discovery_source', 'Found on YouTube'),
('linkedin', 'discovery_source', 'Found on LinkedIn'),
('medium', 'discovery_source', 'Found on Medium'),
('quora', 'discovery_source', 'Found on Quora'),
('web', 'discovery_source', 'Found via web search'),
('reddit_uk_personal_finance', 'discovery_source', 'Found on r/UKPersonalFinance'),
('reddit_uk_property', 'discovery_source', 'Found on r/UKProperty'),
-- Discovery methods
('question_asker', 'discovery_method', 'Found by asking questions'),
('keyword_search', 'discovery_method', 'Found via keyword search'),
('apify_actor', 'discovery_method', 'Found via Apify Actor'),
('manual_entry', 'discovery_method', 'Manually entered'),
-- Role classifications
('founder', 'classification', 'Founder role'),
('technical_builder', 'classification', 'Technical builder role'),
('marketer_with_audience', 'classification', 'Marketer with audience'),
('general_entrepreneur', 'classification', 'General entrepreneur'),
('investor', 'classification', 'Investor'),
('operator', 'classification', 'Operator role'),
('community_builder', 'classification', 'Community builder'),
-- Relationship classifications
('competitor_candidate', 'classification', 'Potential competitor'),
('collaborator_candidate', 'classification', 'Potential collaborator'),
('helper_expert', 'classification', 'Helper/expert'),
('ally_candidate', 'classification', 'Potential ally'),
('investor_candidate', 'classification', 'Potential investor'),
('investee_candidate', 'classification', 'Potential investee'),
('mentor_candidate', 'classification', 'Potential mentor'),
('mentee_candidate', 'classification', 'Potential mentee'),
-- Intent signals
('high_intent', 'intent_signal', 'High intent indicator'),
('budget_mentioned', 'intent_signal', 'Budget mentioned'),
('urgent', 'intent_signal', 'Urgent need'),
('ready_to_act', 'intent_signal', 'Ready to act'),
('seeking_professional', 'intent_signal', 'Seeking professional help')
ON CONFLICT (name) DO NOTHING;

-- Add comments
COMMENT ON TABLE prospect_tags IS 'Master list of tags for categorizing prospects';
COMMENT ON TABLE bl_crm_prospects_tags IS 'Many-to-many relationship between prospects and tags';
COMMENT ON COLUMN bl_crm_prospects.pm_overall_score IS 'ProspectMatcherUK overall score (0-100)';
COMMENT ON COLUMN bl_crm_prospects.converted_to_lead_id IS 'ID of lead this prospect was converted to';

