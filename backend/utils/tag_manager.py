"""
Tag management utility for ProspectMatcherUK.
Handles tag creation, assignment, and queries.
"""
from typing import List, Optional, Dict, Any
from database.prospect_models import ProspectTag


class TagManager:
    """Manages prospect tags"""
    
    # Tag categories
    CATEGORY_DISCOVERY_SOURCE = "discovery_source"
    CATEGORY_DISCOVERY_METHOD = "discovery_method"
    CATEGORY_CLASSIFICATION = "classification"
    CATEGORY_INTENT_SIGNAL = "intent_signal"
    
    # Default tags to ensure exist
    DEFAULT_TAGS = [
        # Discovery sources
        ("reddit", CATEGORY_DISCOVERY_SOURCE, "Found on Reddit"),
        ("twitter", CATEGORY_DISCOVERY_SOURCE, "Found on Twitter/X"),
        ("x", CATEGORY_DISCOVERY_SOURCE, "Found on X (Twitter)"),
        ("youtube", CATEGORY_DISCOVERY_SOURCE, "Found on YouTube"),
        ("linkedin", CATEGORY_DISCOVERY_SOURCE, "Found on LinkedIn"),
        ("medium", CATEGORY_DISCOVERY_SOURCE, "Found on Medium"),
        ("quora", CATEGORY_DISCOVERY_SOURCE, "Found on Quora"),
        ("web", CATEGORY_DISCOVERY_SOURCE, "Found via web search"),
        ("reddit_uk_personal_finance", CATEGORY_DISCOVERY_SOURCE, "Found on r/UKPersonalFinance"),
        ("reddit_uk_property", CATEGORY_DISCOVERY_SOURCE, "Found on r/UKProperty"),
        # Discovery methods
        ("question_asker", CATEGORY_DISCOVERY_METHOD, "Found by asking questions"),
        ("keyword_search", CATEGORY_DISCOVERY_METHOD, "Found via keyword search"),
        ("apify_actor", CATEGORY_DISCOVERY_METHOD, "Found via Apify Actor"),
        ("manual_entry", CATEGORY_DISCOVERY_METHOD, "Manually entered"),
        # Role classifications
        ("founder", CATEGORY_CLASSIFICATION, "Founder role"),
        ("technical_builder", CATEGORY_CLASSIFICATION, "Technical builder role"),
        ("marketer_with_audience", CATEGORY_CLASSIFICATION, "Marketer with audience"),
        ("general_entrepreneur", CATEGORY_CLASSIFICATION, "General entrepreneur"),
        ("investor", CATEGORY_CLASSIFICATION, "Investor"),
        ("operator", CATEGORY_CLASSIFICATION, "Operator role"),
        ("community_builder", CATEGORY_CLASSIFICATION, "Community builder"),
        # Relationship classifications
        ("competitor_candidate", CATEGORY_CLASSIFICATION, "Potential competitor"),
        ("collaborator_candidate", CATEGORY_CLASSIFICATION, "Potential collaborator"),
        ("helper_expert", CATEGORY_CLASSIFICATION, "Helper/expert"),
        ("ally_candidate", CATEGORY_CLASSIFICATION, "Potential ally"),
        ("investor_candidate", CATEGORY_CLASSIFICATION, "Potential investor"),
        ("investee_candidate", CATEGORY_CLASSIFICATION, "Potential investee"),
        ("mentor_candidate", CATEGORY_CLASSIFICATION, "Potential mentor"),
        ("mentee_candidate", CATEGORY_CLASSIFICATION, "Potential mentee"),
        ("question_asker", CATEGORY_CLASSIFICATION, "Question asker"),
        # Intent signals
        ("high_intent", CATEGORY_INTENT_SIGNAL, "High intent indicator"),
        ("budget_mentioned", CATEGORY_INTENT_SIGNAL, "Budget mentioned"),
        ("urgent", CATEGORY_INTENT_SIGNAL, "Urgent need"),
        ("ready_to_act", CATEGORY_INTENT_SIGNAL, "Ready to act"),
        ("seeking_professional", CATEGORY_INTENT_SIGNAL, "Seeking professional help")
    ]
    
    @staticmethod
    def get_discovery_source_tag(platform: str) -> str:
        """Get discovery source tag name for a platform"""
        platform_map = {
            "reddit": "reddit",
            "x": "x",
            "twitter": "twitter",
            "youtube": "youtube",
            "linkedin": "linkedin",
            "medium": "medium",
            "quora": "quora",
            "web": "web"
        }
        return platform_map.get(platform.lower(), "web")
    
    @staticmethod
    def get_classification_tags(role_tags: List[str], relationship_tags: List[str]) -> List[str]:
        """Get all classification tags from role and relationship tags"""
        return role_tags + relationship_tags
    
    @staticmethod
    def get_intent_signal_tags(
        intent_score: Optional[float],
        decision_stage_score: Optional[float],
        has_budget: bool,
        is_urgent: bool
    ) -> List[str]:
        """Get intent signal tags based on scores and indicators"""
        tags = []
        if intent_score and intent_score > 80:
            tags.append("high_intent")
        if decision_stage_score and decision_stage_score == 100:
            tags.append("ready_to_act")
        if decision_stage_score and decision_stage_score >= 90:
            tags.append("seeking_professional")
        if has_budget:
            tags.append("budget_mentioned")
        if is_urgent:
            tags.append("urgent")
        return tags

