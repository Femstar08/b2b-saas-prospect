"""
Database models for storing Reddit posts, ideas, scores, and explanations.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class RedditPost(BaseModel):
    """Reddit post data structure"""
    post_id: str
    title: str
    content: str
    author: str
    subreddit: str
    url: str
    score: int
    num_comments: int
    created_utc: float
    permalink: str


class ExtractedIdea(BaseModel):
    """Extracted B2B SaaS idea"""
    idea_title: str
    idea_description: str
    target_audience: Optional[str] = None
    core_value_proposition: Optional[str] = None


class ResearchResult(BaseModel):
    """Web search research results"""
    sources: list[Dict[str, Any]] = Field(default_factory=list)
    insights: list[str] = Field(default_factory=list)
    market_size_indicators: Optional[str] = None
    competitor_mentions: Optional[str] = None


class ContextSummary(BaseModel):
    """Merged context from Reddit + web research"""
    summary: str
    key_insights: list[str] = Field(default_factory=list)
    market_context: Optional[str] = None


class ScoreBreakdown(BaseModel):
    """Detailed score breakdown across 6 dimensions"""
    novelty: float = Field(ge=0, le=100)
    demand_signal: float = Field(ge=0, le=100)
    feasibility: float = Field(ge=0, le=100)
    competition: float = Field(ge=0, le=100)  # Low competition = high score
    monetisability: float = Field(ge=0, le=100)
    b2b_fit: float = Field(ge=0, le=100)
    
    @property
    def weighted_total(self) -> float:
        """Calculate weighted total score"""
        weights = {
            'novelty': 0.20,
            'demand_signal': 0.20,
            'feasibility': 0.15,
            'competition': 0.15,
            'monetisability': 0.15,
            'b2b_fit': 0.15
        }
        return sum(
            getattr(self, dimension) * weight
            for dimension, weight in weights.items()
        )


class IdeaRecord(BaseModel):
    """Complete idea record for database storage"""
    id: Optional[str] = None
    reddit_post: RedditPost
    extracted_idea: ExtractedIdea
    research_result: Optional[ResearchResult] = None
    context_summary: Optional[ContextSummary] = None
    score_breakdown: Optional[ScoreBreakdown] = None
    explanation: Optional[str] = None
    created_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Supabase storage"""
        return {
            'reddit_post_id': self.reddit_post.post_id,
            'reddit_title': self.reddit_post.title,
            'reddit_content': self.reddit_post.content,
            'reddit_author': self.reddit_post.author,
            'reddit_subreddit': self.reddit_post.subreddit,
            'reddit_url': self.reddit_post.url,
            'reddit_score': self.reddit_post.score,
            'reddit_num_comments': self.reddit_post.num_comments,
            'reddit_created_utc': self.reddit_post.created_utc,
            'reddit_permalink': self.reddit_post.permalink,
            'idea_title': self.extracted_idea.idea_title,
            'idea_description': self.extracted_idea.idea_description,
            'target_audience': self.extracted_idea.target_audience,
            'core_value_proposition': self.extracted_idea.core_value_proposition,
            'research_sources': self.research_result.sources if self.research_result else [],
            'research_insights': self.research_result.insights if self.research_result else [],
            'context_summary': self.context_summary.summary if self.context_summary else None,
            'key_insights': self.context_summary.key_insights if self.context_summary else [],
            'market_context': self.context_summary.market_context if self.context_summary else None,
            'score_novelty': self.score_breakdown.novelty if self.score_breakdown else None,
            'score_demand_signal': self.score_breakdown.demand_signal if self.score_breakdown else None,
            'score_feasibility': self.score_breakdown.feasibility if self.score_breakdown else None,
            'score_competition': self.score_breakdown.competition if self.score_breakdown else None,
            'score_monetisability': self.score_breakdown.monetisability if self.score_breakdown else None,
            'score_b2b_fit': self.score_breakdown.b2b_fit if self.score_breakdown else None,
            'score_total': self.score_breakdown.weighted_total if self.score_breakdown else None,
            'explanation': self.explanation,
            'created_at': self.created_at or datetime.utcnow()
        }

