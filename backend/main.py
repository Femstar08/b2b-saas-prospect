"""
Main FastAPI application with workflow orchestration.
"""
import os
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import agents and utilities
from crawlers.reddit import RedditCrawler
from agents.extractor import ExtractorAgent
from agents.research import ResearchAgent
from agents.context import ContextAgent
from agents.score import ScoreAgent
from agents.explain import ExplainAgent
from database.supabase_client import SupabaseClient
from database.models import IdeaRecord

# ProspectMatcherUK imports
from database.prospect_models import (
    ProspectProfile, ProspectSearchRequest, ProspectSearchResponse,
    LeadConversionRequest, LeadConversionResponse,
    Platform
)
from crawlers.reddit_enhanced import RedditEnhancedCrawler
from crawlers.twitter import TwitterCrawler
from crawlers.youtube import YouTubeCrawler
from crawlers.linkedin import LinkedInCrawler
from crawlers.medium import MediumCrawler
from crawlers.quora import QuoraCrawler
from crawlers.web_search import WebSearchCrawler
from agents.prospect.role_classifier import RoleClassifier
from agents.prospect.relationship_classifier import RelationshipClassifier
from agents.prospect.wealth_classifier import WealthClassifier
from agents.prospect.potential_classifier import PotentialClassifier
from agents.prospect.openness_scorer import OpennessScorer
from agents.prospect.business_alignment_scorer import BusinessAlignmentScorer
from agents.prospect.technical_synergy_scorer import TechnicalSynergyScorer
from agents.prospect.audience_scorer import AudienceScorer
from agents.prospect.question_quality_scorer import QuestionQualityScorer
from agents.prospect.intent_scorer import IntentScorer
from agents.prospect.decision_stage_scorer import DecisionStageScorer
from agents.prospect.overall_scorer import OverallScorer
from agents.prospect.topic_extractor import TopicExtractor
from agents.prospect.help_seeking_scorer import HelpSeekingScorer

app = FastAPI(title="Reddit B2B SaaS Scout API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Next.js default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents and clients
reddit_crawler = RedditCrawler()
extractor_agent = ExtractorAgent()
research_agent = ResearchAgent()
context_agent = ContextAgent()
score_agent = ScoreAgent()
explain_agent = ExplainAgent()

# Initialize ProspectMatcherUK agents and crawlers
reddit_enhanced_crawler = RedditEnhancedCrawler()
twitter_crawler = TwitterCrawler()
youtube_crawler = YouTubeCrawler()
linkedin_crawler = LinkedInCrawler()
medium_crawler = MediumCrawler()
quora_crawler = QuoraCrawler()
web_search_crawler = WebSearchCrawler()

role_classifier = RoleClassifier()
relationship_classifier = RelationshipClassifier()
wealth_classifier = WealthClassifier()
potential_classifier = PotentialClassifier()
openness_scorer = OpennessScorer()
business_alignment_scorer = BusinessAlignmentScorer()
technical_synergy_scorer = TechnicalSynergyScorer()
audience_scorer = AudienceScorer()
question_quality_scorer = QuestionQualityScorer()
intent_scorer = IntentScorer()
decision_stage_scorer = DecisionStageScorer()
overall_scorer = OverallScorer()
topic_extractor = TopicExtractor()
help_seeking_scorer = HelpSeekingScorer()

# Initialize Supabase client (with error handling)
try:
    supabase_client = SupabaseClient()
except Exception as e:
    print(f"Warning: Supabase not initialized: {str(e)}")
    supabase_client = None


# Request/Response models
class ScoutRequest(BaseModel):
    subreddits: List[str]
    limit: int = 10
    sort: str = "hot"
    time_filter: str = "week"


class ScoutResponse(BaseModel):
    message: str
    ideas_processed: int
    ideas_saved: int


class IdeaResponse(BaseModel):
    id: Optional[str]
    idea_title: str
    idea_description: str
    score_total: Optional[float]
    reddit_title: str
    reddit_subreddit: str
    created_at: Optional[datetime]


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Reddit B2B SaaS Scout API",
        "version": "1.0.0"
    }


@app.post("/api/scout", response_model=ScoutResponse)
async def scout_ideas(
    request: ScoutRequest,
    background_tasks: BackgroundTasks
):
    """
    Main endpoint to scout Reddit for B2B SaaS ideas.
    Processes ideas asynchronously in the background.
    """
    try:
        # Fetch Reddit posts
        posts = reddit_crawler.fetch_posts(
            subreddits=request.subreddits,
            limit=request.limit,
            sort=request.sort,
            time_filter=request.time_filter
        )
        
        if not posts:
            return ScoutResponse(
                message="No posts found",
                ideas_processed=0,
                ideas_saved=0
            )
        
        # Process ideas in background
        background_tasks.add_task(process_ideas_workflow, posts)
        
        return ScoutResponse(
            message=f"Processing {len(posts)} posts in background",
            ideas_processed=len(posts),
            ideas_saved=0  # Will be updated as processing completes
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def process_ideas_workflow(posts: List):
    """
    Main workflow: Process each Reddit post through all agents.
    """
    saved_count = 0
    
    for post in posts:
        try:
            # Step 1: Extract idea
            idea = extractor_agent.extract_idea(post)
            
            # Step 2: Research idea
            research = research_agent.research_idea(idea)
            
            # Step 3: Create context summary
            context = context_agent.create_summary(post, idea, research)
            
            # Step 4: Score idea
            score_breakdown = score_agent.score_idea(context)
            
            # Step 5: Explain score
            explanation = explain_agent.explain_score(context, score_breakdown)
            
            # Step 6: Create complete record
            idea_record = IdeaRecord(
                reddit_post=post,
                extracted_idea=idea,
                research_result=research,
                context_summary=context,
                score_breakdown=score_breakdown,
                explanation=explanation,
                created_at=datetime.utcnow()
            )
            
            # Step 7: Save to database
            if supabase_client:
                record_id = supabase_client.save_idea(idea_record)
                if record_id:
                    saved_count += 1
                    print(f"Saved idea: {idea.idea_title} (ID: {record_id})")
            else:
                print(f"Supabase not available, skipping save for: {idea.idea_title}")
            
        except Exception as e:
            print(f"Error processing post {post.post_id}: {str(e)}")
            continue
    
    print(f"Workflow complete: {saved_count} ideas saved")


@app.get("/api/ideas", response_model=List[IdeaResponse])
async def get_ideas(
    limit: int = 100,
    offset: int = 0,
    order_by: str = "created_at",
    ascending: bool = False
):
    """
    Fetch ideas from database.
    Filtering and sorting handled here (can be moved to frontend).
    """
    if not supabase_client:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        ideas = supabase_client.get_ideas(
            limit=limit,
            offset=offset,
            order_by=order_by,
            ascending=ascending
        )
        
        return [
            IdeaResponse(
                id=idea.get("id"),
                idea_title=idea.get("idea_title", ""),
                idea_description=idea.get("idea_description", ""),
                score_total=idea.get("score_total"),
                reddit_title=idea.get("reddit_title", ""),
                reddit_subreddit=idea.get("reddit_subreddit", ""),
                created_at=idea.get("created_at")
            )
            for idea in ideas
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/ideas/{idea_id}")
async def get_idea_detail(idea_id: str):
    """Get full details of a specific idea"""
    if not supabase_client:
        raise HTTPException(status_code=503, detail="Database not available")
    
    idea = supabase_client.get_idea_by_id(idea_id)
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    
    return idea


# ProspectMatcherUK endpoints
@app.post("/api/prospects/search", response_model=ProspectSearchResponse)
async def search_prospects(
    request: ProspectSearchRequest,
    background_tasks: BackgroundTasks
):
    """
    Main endpoint to search for prospects across multiple platforms.
    Processes prospects asynchronously in the background.
    """
    try:
        # Start background processing
        background_tasks.add_task(
            process_prospects_workflow,
            request.keywords,
            request.includePlatforms,
            request.countryFilter,
            request.maxResults,
            request.minOverallScore,
            request.onlyNewProfiles
        )
        
        return ProspectSearchResponse(
            message=f"Processing prospects for {len(request.keywords)} keywords",
            profiles_processed=0,
            profiles_saved=0
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def process_prospects_workflow(
    keywords: List[str],
    include_platforms: Optional[List[str]],
    country_filter: Optional[str],
    max_results: int,
    min_overall_score: Optional[float],
    only_new_profiles: bool
):
    """
    Main workflow: Process prospects through all agents.
    """
    saved_count = 0
    processed_count = 0
    
    # Determine platforms to search
    platforms_to_search = include_platforms or ["reddit", "x", "youtube", "web"]
    
    # Map platform names to crawlers
    crawler_map = {
        "reddit": reddit_enhanced_crawler,
        "x": twitter_crawler,
        "twitter": twitter_crawler,
        "youtube": youtube_crawler,
        "linkedin": linkedin_crawler,
        "medium": medium_crawler,
        "quora": quora_crawler,
        "web": web_search_crawler
    }
    
    # Collect profiles from all platforms
    all_profiles = []
    for platform_name in platforms_to_search:
        crawler = crawler_map.get(platform_name.lower())
        if not crawler:
            continue
        
        try:
            profiles = crawler.search_prospects(
                keywords=keywords,
                country_filter=country_filter,
                max_results=max_results // len(platforms_to_search)
            )
            all_profiles.extend(profiles)
        except Exception as e:
            print(f"Error searching {platform_name}: {str(e)}")
            continue
    
    # Process each profile through classification and scoring
    for profile in all_profiles:
        try:
            processed_count += 1
            
            # Step 1: Extract topics
            topics = topic_extractor.extract_topics(profile)
            profile.topics_detected = topics
            
            # Step 2: Classify roles
            role_tags = role_classifier.classify_roles(profile)
            profile.classification.role_tags = role_tags
            
            # Step 3: Classify relationships
            relationship_tags = relationship_classifier.classify_relationships(profile)
            profile.classification.relationship_tags = relationship_tags
            
            # Add question_asker tag if profile contains questions
            from utils.question_detector import QuestionDetector
            question_detector = QuestionDetector()
            profile_text = f"{profile.bio or ''} {' '.join([c.text for c in profile.recent_content_sample[:3]])}"
            if question_detector.contains_question(profile_text):
                if "question_asker" not in profile.classification.relationship_tags:
                    profile.classification.relationship_tags.append("question_asker")
            
            # Step 4: Classify wealth tier
            wealth_tier = wealth_classifier.classify_wealth_tier(profile)
            profile.classification.wealth_tier = wealth_tier
            
            # Step 5: Classify potential tier
            potential_tier = potential_classifier.classify_potential_tier(profile)
            profile.classification.potential_tier = potential_tier
            
            # Step 6: Score openness
            openness_score, openness_tag = openness_scorer.score_openness(profile)
            profile.scores.openness_score = openness_score
            profile.classification.openness_tag = openness_tag
            
            # Step 7: Score business alignment
            business_score = business_alignment_scorer.score_alignment(profile)
            profile.scores.business_alignment_score = business_score
            
            # Step 8: Score technical synergy
            tech_score = technical_synergy_scorer.score_synergy(profile)
            profile.scores.technical_synergy_score = tech_score
            
            # Step 9: Score audience
            audience_score = audience_scorer.score_audience(profile)
            profile.scores.audience_score = audience_score
            
            # Step 10: Score wealth potential (based on wealth tier)
            if wealth_tier and wealth_tier.value:
                wealth_scores = {
                    "high_net_worth": 90.0,
                    "upper_mid": 70.0,
                    "early_stage_or_emerging": 40.0,
                    "unknown": 50.0
                }
                profile.scores.wealth_potential_score = wealth_scores.get(wealth_tier.value, 50.0)
            else:
                profile.scores.wealth_potential_score = 50.0
            
            # Step 11: Score question quality
            question_score = question_quality_scorer.score_quality(profile)
            profile.scores.question_quality_score = question_score
            
            # Step 12: Score intent
            intent_score = intent_scorer.score_intent(profile)
            profile.scores.intent_score = intent_score
            
            # Step 13: Score decision stage
            decision_score = decision_stage_scorer.score_decision_stage(profile)
            profile.scores.decision_stage_score = decision_score
            
            # Step 13b: Score help seeking
            help_seeking_score = help_seeking_scorer.score_help_seeking(profile)
            profile.scores.help_seeking_score = help_seeking_score
            
            # Step 14: Calculate overall score
            overall_score = overall_scorer.calculate_overall_score(profile)
            profile.scores.overall_score = overall_score
            
            # Step 15: Check if should retain (regardless of score)
            should_retain = overall_scorer.should_retain_profile(profile)
            
            # Step 16: Apply minOverallScore filter (unless should retain)
            if not should_retain and min_overall_score is not None:
                if overall_score < min_overall_score:
                    continue
            
            # Step 17: Save to database (bl_crm_prospects)
            if supabase_client:
                record_id = supabase_client.save_prospect_profile(
                    profile,
                    only_new=only_new_profiles
                )
                if record_id:
                    saved_count += 1
                    
                    # Step 18: Assign tags to prospect
                    from utils.tag_manager import TagManager
                    tag_manager = TagManager()
                    
                    # Add discovery source tag
                    discovery_tag = tag_manager.get_discovery_source_tag(profile.platform.value)
                    supabase_client.add_prospect_tag(
                        record_id,
                        discovery_tag,
                        TagManager.CATEGORY_DISCOVERY_SOURCE
                    )
                    
                    # Add discovery method tag (default to keyword_search, can be enhanced)
                    supabase_client.add_prospect_tag(
                        record_id,
                        "keyword_search",
                        TagManager.CATEGORY_DISCOVERY_METHOD
                    )
                    
                    # Add question_asker tag if applicable
                    if "question_asker" in profile.classification.relationship_tags:
                        supabase_client.add_prospect_tag(
                            record_id,
                            "question_asker",
                            TagManager.CATEGORY_DISCOVERY_METHOD
                        )
                    
                    # Add classification tags (roles and relationships)
                    classification_tags = tag_manager.get_classification_tags(
                        profile.classification.role_tags,
                        profile.classification.relationship_tags
                    )
                    supabase_client.add_prospect_tags(
                        record_id,
                        classification_tags,
                        TagManager.CATEGORY_CLASSIFICATION
                    )
                    
                    # Add intent signal tags
                    from utils.intent_analyzer import IntentAnalyzer
                    intent_analyzer = IntentAnalyzer()
                    profile_text = f"{profile.bio or ''} {' '.join([c.text for c in profile.recent_content_sample[:3]])}"
                    intent_data = intent_analyzer.analyze_intent(profile_text)
                    
                    intent_tags = tag_manager.get_intent_signal_tags(
                        profile.scores.intent_score,
                        profile.scores.decision_stage_score,
                        intent_data.get("has_budget_mention", False),
                        intent_data.get("has_urgency", False)
                    )
                    supabase_client.add_prospect_tags(
                        record_id,
                        intent_tags,
                        TagManager.CATEGORY_INTENT_SIGNAL
                    )
                    
                    print(f"Saved prospect: {profile.name} (ID: {record_id}, Score: {overall_score:.1f})")
            else:
                print(f"Supabase not available, skipping save for: {profile.name}")
            
        except Exception as e:
            print(f"Error processing prospect {profile.name}: {str(e)}")
            continue
    
    print(f"Prospects workflow complete: {processed_count} processed, {saved_count} saved")


@app.get("/api/prospects")
async def get_prospects(
    limit: int = 100,
    offset: int = 0,
    order_by: str = "overall_score",
    ascending: bool = False,
    min_overall_score: Optional[float] = None,
    platform: Optional[str] = None,
    country_filter: Optional[str] = None,
    role_tag: Optional[str] = None,
    relationship_tag: Optional[str] = None
):
    """
    Fetch prospect profiles from database with filtering.
    """
    if not supabase_client:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        role_tags = [role_tag] if role_tag else None
        relationship_tags = [relationship_tag] if relationship_tag else None
        
        prospects = supabase_client.get_prospect_profiles(
            limit=limit,
            offset=offset,
            order_by=order_by,
            ascending=ascending,
            min_overall_score=min_overall_score,
            platform=platform,
            country_filter=country_filter,
            role_tags=role_tags,
            relationship_tags=relationship_tags
        )
        
        # Include tags for each prospect
        for prospect in prospects:
            tags = supabase_client.get_prospect_tags(prospect["id"])
            prospect["tags"] = tags
        
        return prospects
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/prospects/{prospect_id}")
async def get_prospect_detail(prospect_id: str):
    """Get full details of a specific prospect"""
    if not supabase_client:
        raise HTTPException(status_code=503, detail="Database not available")
    
    prospect = supabase_client.get_prospect_by_id(prospect_id)
    if not prospect:
        raise HTTPException(status_code=404, detail="Prospect not found")
    
    # Include tags
    tags = supabase_client.get_prospect_tags(prospect_id)
    prospect["tags"] = tags
    
    return prospect


# Tag management endpoints
@app.get("/api/prospects/tags")
async def get_all_tags(category: Optional[str] = None):
    """Get all available tags, optionally filtered by category"""
    try:
        if not supabase_client:
            raise HTTPException(status_code=500, detail="Supabase not initialized")
        
        tags = supabase_client.get_all_tags(category)
        return {"tags": tags}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/prospects/{prospect_id}/tags")
async def get_prospect_tags_endpoint(prospect_id: str):
    """Get all tags for a prospect"""
    try:
        if not supabase_client:
            raise HTTPException(status_code=500, detail="Supabase not initialized")
        
        tags = supabase_client.get_prospect_tags(prospect_id)
        return {"tags": tags}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/prospects/{prospect_id}/tags")
async def add_prospect_tag_endpoint(
    prospect_id: str,
    tag_name: str,
    category: Optional[str] = None
):
    """Add a tag to a prospect"""
    try:
        if not supabase_client:
            raise HTTPException(status_code=500, detail="Supabase not initialized")
        
        success = supabase_client.add_prospect_tag(prospect_id, tag_name, category)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to add tag")
        
        return {"success": True, "message": f"Tag '{tag_name}' added to prospect"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/prospects/{prospect_id}/tags/{tag_id}")
async def remove_prospect_tag_endpoint(prospect_id: str, tag_id: str):
    """Remove a tag from a prospect"""
    try:
        if not supabase_client:
            raise HTTPException(status_code=500, detail="Supabase not initialized")
        
        success = supabase_client.remove_prospect_tag(prospect_id, tag_id)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to remove tag")
        
        return {"success": True, "message": "Tag removed from prospect"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/prospects/by-tag/{tag_name}")
async def get_prospects_by_tag_endpoint(
    tag_name: str,
    limit: int = 100,
    offset: int = 0
):
    """Get prospects that have a specific tag"""
    try:
        if not supabase_client:
            raise HTTPException(status_code=500, detail="Supabase not initialized")
        
        prospects = supabase_client.get_prospects_by_tag(tag_name, limit, offset)
        return {"prospects": prospects, "tag": tag_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Lead conversion endpoint
@app.post("/api/prospects/{prospect_id}/convert-to-lead", response_model=LeadConversionResponse)
async def convert_prospect_to_lead_endpoint(
    prospect_id: str,
    request: Optional[LeadConversionRequest] = None
):
    """Convert a prospect to a lead, preserving tags"""
    try:
        if not supabase_client:
            raise HTTPException(status_code=500, detail="Supabase not initialized")
        
        # Check if prospect exists
        prospect = supabase_client.get_prospect_by_id(prospect_id)
        if not prospect:
            raise HTTPException(status_code=404, detail="Prospect not found")
        
        # Check if already converted
        if prospect.get("converted_to_lead_id"):
            raise HTTPException(
                status_code=400,
                detail=f"Prospect already converted to lead: {prospect['converted_to_lead_id']}"
            )
        
        # Convert to lead
        preserve_tags = request.preserve_tags if request else True
        additional_notes = request.additional_notes if request else None
        
        lead_id = supabase_client.convert_prospect_to_lead(
            prospect_id,
            preserve_tags=preserve_tags,
            additional_notes=additional_notes
        )
        
        if not lead_id:
            raise HTTPException(status_code=500, detail="Failed to convert prospect to lead")
        
        return LeadConversionResponse(
            success=True,
            lead_id=lead_id,
            message=f"Prospect converted to lead successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

