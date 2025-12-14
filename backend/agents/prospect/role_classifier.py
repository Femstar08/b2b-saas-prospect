"""
Role classification agent for ProspectMatcherUK.
Classifies profiles into role tags: founder, technical_builder, marketer_with_audience, etc.
"""
import os
from openai import OpenAI
from typing import List
from database.prospect_models import ProspectProfile, RoleTag


class RoleClassifier:
    """Agent that classifies profiles by professional role"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def classify_roles(self, profile: ProspectProfile) -> List[str]:
        """
        Classify profile into role tags.
        
        Args:
            profile: ProspectProfile to classify
        
        Returns:
            List of role tag strings
        """
        # First, use keyword matching for quick classification
        keyword_tags = self._keyword_classification(profile)
        
        # Then, use LLM for more nuanced classification
        llm_tags = self._llm_classification(profile)
        
        # Combine and deduplicate
        all_tags = list(set(keyword_tags + llm_tags))
        
        return all_tags
    
    def _keyword_classification(self, profile: ProspectProfile) -> List[str]:
        """Fast keyword-based role classification"""
        tags = []
        text = self._get_profile_text(profile).lower()
        
        # Founder
        founder_keywords = [
            "founder", "co-founder", "owner", "ceo", "managing director",
            "principal", "partner", "entrepreneur"
        ]
        if any(keyword in text for keyword in founder_keywords):
            tags.append(RoleTag.FOUNDER.value)
        
        # Technical Builder
        technical_keywords = [
            "developer", "engineer", "data scientist", "ml", "ai engineer",
            "full-stack", "cto", "built", "open-source", "github"
        ]
        if any(keyword in text for keyword in technical_keywords):
            tags.append(RoleTag.TECHNICAL_BUILDER.value)
        
        # Marketer with Audience
        marketer_keywords = [
            "content creator", "youtuber", "newsletter", "audience",
            "community", "personal brand", "influencer"
        ]
        if any(keyword in text for keyword in marketer_keywords):
            # Check follower threshold
            if profile.followers_count > 10000 or profile.subscribers_count > 5000:
                tags.append(RoleTag.MARKETER_WITH_AUDIENCE.value)
        
        # General Entrepreneur
        entrepreneur_keywords = [
            "consultant", "freelancer", "coach", "business owner",
            "side-hustler", "bootstrapped", "agency owner", "sme"
        ]
        if any(keyword in text for keyword in entrepreneur_keywords):
            tags.append(RoleTag.GENERAL_ENTREPRENEUR.value)
        
        # Investor
        investor_keywords = [
            "angel investor", "vc", "venture partner", "lp",
            "invests in", "backing founders", "portfolio"
        ]
        if any(keyword in text for keyword in investor_keywords):
            tags.append(RoleTag.INVESTOR.value)
        
        # Operator
        operator_keywords = [
            "coo", "operations", "delivery lead", "service manager",
            "product operations"
        ]
        if any(keyword in text for keyword in operator_keywords):
            tags.append(RoleTag.OPERATOR.value)
        
        # Community Builder
        community_keywords = [
            "community lead", "community manager", "host of meetup",
            "discord", "slack", "fb group"
        ]
        if any(keyword in text for keyword in community_keywords):
            tags.append(RoleTag.COMMUNITY_BUILDER.value)
        
        return tags
    
    def _llm_classification(self, profile: ProspectProfile) -> List[str]:
        """LLM-based role classification for nuanced cases"""
        try:
            prompt = self._build_classification_prompt(profile)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at classifying professional roles. Analyze profiles and assign role tags based on their professional persona."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result.get("role_tags", [])
            
        except Exception as e:
            print(f"Error in LLM role classification: {str(e)}")
            return []
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile for analysis"""
        parts = []
        if profile.headline:
            parts.append(profile.headline)
        if profile.bio:
            parts.append(profile.bio)
        if profile.company_name:
            parts.append(profile.company_name)
        for content in profile.recent_content_sample[:3]:
            parts.append(content.text)
        return " ".join(parts)
    
    def _build_classification_prompt(self, profile: ProspectProfile) -> str:
        """Build prompt for role classification"""
        text = self._get_profile_text(profile)
        
        return f"""Analyze this professional profile and assign role tags.

Profile Information:
- Name: {profile.name or 'Unknown'}
- Headline: {profile.headline or 'N/A'}
- Bio: {profile.bio or 'N/A'}
- Company: {profile.company_name or 'N/A'}
- Followers: {profile.followers_count}
- Subscribers: {profile.subscribers_count}

Profile Text:
{text[:1000]}

Available Role Tags:
- founder: Founder, co-founder, owner, CEO, managing director, principal, partner, entrepreneur
- technical_builder: Developer, engineer, data scientist, ML/AI engineer, full-stack, CTO, built products, open-source contributor
- marketer_with_audience: Content creator, YouTuber, newsletter owner, has significant audience, personal brand, influencer
- general_entrepreneur: Consultant, freelancer, coach, business owner, side-hustler, bootstrapped, agency owner, SME
- investor: Angel investor, VC, venture partner, LP, invests in startups, backing founders, portfolio manager
- operator: COO, operations lead, delivery lead, service manager, product operations
- community_builder: Community lead, community manager, meetup host, Discord/Slack/FB group owner

Instructions:
1. Analyze the profile text and professional indicators
2. Assign ALL applicable role tags (profiles can have multiple roles)
3. Be generous - if there's any indication of a role, include it

Return your response as JSON with this exact key:
{{
    "role_tags": ["tag1", "tag2", ...]
}}"""

