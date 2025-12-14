"""
Data models for ProspectMatcherUK prospect profiles.
Adapted to work with bl_crm_prospects table.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field
from enum import Enum


class Platform(str, Enum):
    """Supported platforms"""
    LINKEDIN = "linkedin"
    X = "x"
    TWITTER = "twitter"
    YOUTUBE = "youtube"
    REDDIT = "reddit"
    MEDIUM = "medium"
    QUORA = "quora"
    WEB = "web"


class WealthTier(str, Enum):
    """Wealth tier classifications"""
    HIGH_NET_WORTH = "high_net_worth"
    UPPER_MID = "upper_mid"
    EARLY_STAGE_OR_EMERGING = "early_stage_or_emerging"
    UNKNOWN = "unknown"


class PotentialTier(str, Enum):
    """Potential tier classifications"""
    HIGH_POTENTIAL = "high_potential"
    MEDIUM_POTENTIAL = "medium_potential"
    LOW_POTENTIAL = "low_potential"


class OpennessTag(str, Enum):
    """Openness to collaboration tags"""
    OPEN = "open"
    NEUTRAL = "neutral"
    CLOSED = "closed"
    UNKNOWN = "unknown"


class RoleTag(str, Enum):
    """Role classification tags"""
    FOUNDER = "founder"
    TECHNICAL_BUILDER = "technical_builder"
    MARKETER_WITH_AUDIENCE = "marketer_with_audience"
    GENERAL_ENTREPRENEUR = "general_entrepreneur"
    INVESTOR = "investor"
    OPERATOR = "operator"
    COMMUNITY_BUILDER = "community_builder"


class RelationshipTag(str, Enum):
    """Relationship classification tags"""
    COMPETITOR_CANDIDATE = "competitor_candidate"
    COLLABORATOR_CANDIDATE = "collaborator_candidate"
    HELPER_EXPERT = "helper_expert"
    ALLY_CANDIDATE = "ally_candidate"
    INVESTOR_CANDIDATE = "investor_candidate"
    INVESTEE_CANDIDATE = "investee_candidate"
    MENTOR_CANDIDATE = "mentor_candidate"
    MENTEE_CANDIDATE = "mentee_candidate"
    QUESTION_ASKER = "question_asker"


class ContentSample(BaseModel):
    """Recent content sample"""
    text: str
    date: Optional[str] = None
    url: Optional[str] = None
    engagement: Optional[int] = None


class ProfileScores(BaseModel):
    """All scoring dimensions for a prospect"""
    business_alignment_score: Optional[float] = Field(None, ge=0, le=100)
    technical_synergy_score: Optional[float] = Field(None, ge=0, le=100)
    audience_score: Optional[float] = Field(None, ge=0, le=100)
    wealth_potential_score: Optional[float] = Field(None, ge=0, le=100)
    openness_score: Optional[float] = Field(None, ge=0, le=100)
    question_quality_score: Optional[float] = Field(None, ge=0, le=100)
    intent_score: Optional[float] = Field(None, ge=0, le=100)
    decision_stage_score: Optional[float] = Field(None, ge=0, le=100)
    help_seeking_score: Optional[float] = Field(None, ge=0, le=100)
    overall_score: Optional[float] = Field(None, ge=0, le=100)
    
    def calculate_overall_score(self) -> float:
        """Calculate weighted overall score with boosts"""
        weights = {
            'business_alignment_score': 0.20,
            'technical_synergy_score': 0.15,
            'audience_score': 0.10,
            'wealth_potential_score': 0.10,
            'openness_score': 0.20,
            'question_quality_score': 0.10,
            'intent_score': 0.15,
            'decision_stage_score': 0.10
        }
        
        total = 0.0
        for dimension, weight in weights.items():
            score = getattr(self, dimension)
            if score is not None:
                total += score * weight
        
        # Apply boosts
        if self.intent_score and self.intent_score > 80:
            total += 10
        if self.decision_stage_score and self.decision_stage_score == 100:
            total += 15
        
        return min(100.0, total)


class ProfileClassification(BaseModel):
    """Classification data for a prospect"""
    role_tags: List[str] = Field(default_factory=list)
    relationship_tags: List[str] = Field(default_factory=list)
    wealth_tier: Optional[WealthTier] = None
    potential_tier: Optional[PotentialTier] = None
    openness_tag: Optional[OpennessTag] = None


class ProspectTag(BaseModel):
    """Tag definition"""
    id: Optional[str] = None
    name: str
    category: Optional[str] = None  # 'discovery_source', 'classification', 'intent_signal', 'discovery_method'
    description: Optional[str] = None
    created_at: Optional[datetime] = None


class ProspectProfile(BaseModel):
    """Complete prospect profile data structure - maps to bl_crm_prospects"""
    id: Optional[str] = None
    
    # Profile identification
    name: Optional[str] = None
    username: Optional[str] = None
    profile_url: str
    platform: Platform
    
    # Basic information
    location: Optional[str] = None
    headline: Optional[str] = None
    bio: Optional[str] = None
    company_name: Optional[str] = None
    company_size_hints: Optional[str] = None
    
    # Engagement metrics
    followers_count: int = 0
    subscribers_count: int = 0
    karma_score: int = 0
    account_age_days: Optional[int] = None
    
    # Classification
    classification: ProfileClassification = Field(default_factory=ProfileClassification)
    
    # Scores
    scores: ProfileScores = Field(default_factory=ProfileScores)
    
    # Content
    recent_content_sample: List[ContentSample] = Field(default_factory=list)
    topics_detected: List[str] = Field(default_factory=list)
    
    # Metadata
    data_source_run_id: Optional[str] = None
    country_filter: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Supabase storage (bl_crm_prospects table)"""
        # Calculate overall score if not set
        if self.scores.overall_score is None:
            self.scores.overall_score = self.scores.calculate_overall_score()
        
        # Map to bl_crm_prospects columns with pm_ prefix
        return {
            # Standard CRM fields (assuming these exist in bl_crm_prospects)
            'name': self.name,
            'company_name': self.company_name,
            # ProspectMatcherUK specific fields (pm_ prefix)
            'pm_profile_url': self.profile_url,
            'pm_platform': self.platform.value,
            'pm_username': self.username,
            'pm_followers_count': self.followers_count,
            'pm_subscribers_count': self.subscribers_count,
            'pm_karma_score': self.karma_score,
            'pm_account_age_days': self.account_age_days,
            'pm_role_tags': self.classification.role_tags,
            'pm_relationship_tags': self.classification.relationship_tags,
            'pm_wealth_tier': self.classification.wealth_tier.value if self.classification.wealth_tier else None,
            'pm_potential_tier': self.classification.potential_tier.value if self.classification.potential_tier else None,
            'pm_openness_tag': self.classification.openness_tag.value if self.classification.openness_tag else None,
            'pm_business_alignment_score': self.scores.business_alignment_score,
            'pm_technical_synergy_score': self.scores.technical_synergy_score,
            'pm_audience_score': self.scores.audience_score,
            'pm_wealth_potential_score': self.scores.wealth_potential_score,
            'pm_openness_score': self.scores.openness_score,
            'pm_question_quality_score': self.scores.question_quality_score,
            'pm_intent_score': self.scores.intent_score,
            'pm_decision_stage_score': self.scores.decision_stage_score,
            'pm_help_seeking_score': self.scores.help_seeking_score,
            'pm_overall_score': self.scores.overall_score,
            'pm_recent_content_sample': [
                {
                    'text': content.text,
                    'date': content.date,
                    'url': content.url,
                    'engagement': content.engagement
                }
                for content in self.recent_content_sample
            ],
            'pm_topics_detected': self.topics_detected,
            'pm_data_source_run_id': self.data_source_run_id,
            'pm_country_filter': self.country_filter
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProspectProfile':
        """Create ProspectProfile from Supabase dictionary (bl_crm_prospects table)"""
        # Handle both pm_ prefixed and non-prefixed fields for backward compatibility
        def get_field(key: str, pm_key: str = None) -> Any:
            pm_key = pm_key or f'pm_{key}'
            return data.get(pm_key) or data.get(key)
        
        classification = ProfileClassification(
            role_tags=get_field('role_tags', 'pm_role_tags') or [],
            relationship_tags=get_field('relationship_tags', 'pm_relationship_tags') or [],
            wealth_tier=WealthTier(data['pm_wealth_tier']) if data.get('pm_wealth_tier') else None,
            potential_tier=PotentialTier(data['pm_potential_tier']) if data.get('pm_potential_tier') else None,
            openness_tag=OpennessTag(data['pm_openness_tag']) if data.get('pm_openness_tag') else None
        )
        
        scores = ProfileScores(
            business_alignment_score=get_field('business_alignment_score', 'pm_business_alignment_score'),
            technical_synergy_score=get_field('technical_synergy_score', 'pm_technical_synergy_score'),
            audience_score=get_field('audience_score', 'pm_audience_score'),
            wealth_potential_score=get_field('wealth_potential_score', 'pm_wealth_potential_score'),
            openness_score=get_field('openness_score', 'pm_openness_score'),
            question_quality_score=get_field('question_quality_score', 'pm_question_quality_score'),
            intent_score=get_field('intent_score', 'pm_intent_score'),
            decision_stage_score=get_field('decision_stage_score', 'pm_decision_stage_score'),
            help_seeking_score=get_field('help_seeking_score', 'pm_help_seeking_score'),
            overall_score=get_field('overall_score', 'pm_overall_score')
        )
        
        content_samples = [
            ContentSample(**content) if isinstance(content, dict) else ContentSample(text=str(content))
            for content in (get_field('recent_content_sample', 'pm_recent_content_sample') or [])
        ]
        
        return cls(
            id=str(data.get('id', '')),
            name=data.get('name'),
            username=get_field('username', 'pm_username'),
            profile_url=get_field('profile_url', 'pm_profile_url') or '',
            platform=Platform(data.get('pm_platform') or data.get('platform', 'web')),
            location=data.get('location'),
            headline=data.get('headline'),
            bio=data.get('bio'),
            company_name=data.get('company_name'),
            company_size_hints=data.get('company_size_hints'),
            followers_count=get_field('followers_count', 'pm_followers_count') or 0,
            subscribers_count=get_field('subscribers_count', 'pm_subscribers_count') or 0,
            karma_score=get_field('karma_score', 'pm_karma_score') or 0,
            account_age_days=get_field('account_age_days', 'pm_account_age_days'),
            classification=classification,
            scores=scores,
            recent_content_sample=content_samples,
            topics_detected=get_field('topics_detected', 'pm_topics_detected') or [],
            data_source_run_id=get_field('data_source_run_id', 'pm_data_source_run_id'),
            country_filter=get_field('country_filter', 'pm_country_filter'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )


class ProspectSearchRequest(BaseModel):
    """Request model for prospect search"""
    keywords: List[str]
    includePlatforms: Optional[List[str]] = None
    countryFilter: Optional[str] = None
    maxResults: int = 100
    minOverallScore: Optional[float] = Field(None, ge=0, le=100)
    onlyNewProfiles: bool = False


class ProspectSearchResponse(BaseModel):
    """Response model for prospect search"""
    message: str
    profiles_processed: int
    profiles_saved: int


class LeadConversionRequest(BaseModel):
    """Request model for converting prospect to lead"""
    prospect_id: str
    preserve_tags: bool = True
    additional_notes: Optional[str] = None


class LeadConversionResponse(BaseModel):
    """Response model for lead conversion"""
    success: bool
    lead_id: Optional[str] = None
    message: str
