-- Initial schema for Reddit B2B SaaS Scout
-- Run this migration in your Supabase SQL editor

CREATE TABLE IF NOT EXISTS ideas (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    
    -- Reddit post data
    reddit_post_id TEXT NOT NULL,
    reddit_title TEXT NOT NULL,
    reddit_content TEXT,
    reddit_author TEXT,
    reddit_subreddit TEXT NOT NULL,
    reddit_url TEXT,
    reddit_score INTEGER DEFAULT 0,
    reddit_num_comments INTEGER DEFAULT 0,
    reddit_created_utc NUMERIC,
    reddit_permalink TEXT,
    
    -- Extracted idea
    idea_title TEXT NOT NULL,
    idea_description TEXT NOT NULL,
    target_audience TEXT,
    core_value_proposition TEXT,
    
    -- Research data (stored as JSONB)
    research_sources JSONB DEFAULT '[]'::jsonb,
    research_insights JSONB DEFAULT '[]'::jsonb,
    market_context TEXT,
    
    -- Context summary
    context_summary TEXT,
    key_insights JSONB DEFAULT '[]'::jsonb,
    
    -- Scores
    score_novelty NUMERIC(5, 2),
    score_demand_signal NUMERIC(5, 2),
    score_feasibility NUMERIC(5, 2),
    score_competition NUMERIC(5, 2),
    score_monetisability NUMERIC(5, 2),
    score_b2b_fit NUMERIC(5, 2),
    score_total NUMERIC(5, 2),
    
    -- Explanation
    explanation TEXT,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_ideas_created_at ON ideas(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_ideas_score_total ON ideas(score_total DESC);
CREATE INDEX IF NOT EXISTS idx_ideas_subreddit ON ideas(reddit_subreddit);
CREATE INDEX IF NOT EXISTS idx_ideas_reddit_post_id ON ideas(reddit_post_id);

-- Create updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_ideas_updated_at BEFORE UPDATE ON ideas
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Add comments for documentation
COMMENT ON TABLE ideas IS 'Stores Reddit posts, extracted B2B SaaS ideas, research, scores, and explanations';
COMMENT ON COLUMN ideas.score_total IS 'Weighted total score (0-100)';
COMMENT ON COLUMN ideas.research_sources IS 'JSON array of web search sources';
COMMENT ON COLUMN ideas.research_insights IS 'JSON array of research insights';
COMMENT ON COLUMN ideas.key_insights IS 'JSON array of key insights from context summary';

