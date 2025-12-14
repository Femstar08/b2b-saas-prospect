"""
Business alignment scoring agent for ProspectMatcherUK.
Scores profiles on keyword overlap and service similarity (0-100).
"""
import os
from openai import OpenAI
from typing import List, Optional
from database.prospect_models import ProspectProfile


class BusinessAlignmentScorer:
    """Agent that scores business alignment"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def score_alignment(
        self,
        profile: ProspectProfile,
        user_keywords: Optional[List[str]] = None,
        user_services: Optional[List[str]] = None
    ) -> float:
        """
        Score business alignment based on keyword overlap and service similarity.
        
        Args:
            profile: ProspectProfile to score
            user_keywords: User's keywords for matching
            user_services: User's services for similarity
        
        Returns:
            Score from 0-100
        """
        # Calculate keyword overlap
        keyword_score = self._calculate_keyword_overlap(profile, user_keywords)
        
        # Calculate service similarity
        service_score = self._calculate_service_similarity(profile, user_services)
        
        # Weighted combination
        if keyword_score is not None and service_score is not None:
            return (keyword_score * 0.6) + (service_score * 0.4)
        elif keyword_score is not None:
            return keyword_score
        elif service_score is not None:
            return service_score
        else:
            # Use LLM if no user context
            return self._llm_score(profile)
    
    def _calculate_keyword_overlap(
        self,
        profile: ProspectProfile,
        user_keywords: Optional[List[str]]
    ) -> Optional[float]:
        """Calculate keyword overlap score"""
        if not user_keywords:
            return None
        
        text = self._get_profile_text(profile).lower()
        user_keywords_lower = [kw.lower() for kw in user_keywords]
        
        matches = sum(1 for kw in user_keywords_lower if kw in text)
        overlap_ratio = matches / len(user_keywords) if user_keywords else 0
        
        # Scale to 0-100
        return min(100, overlap_ratio * 100)
    
    def _calculate_service_similarity(
        self,
        profile: ProspectProfile,
        user_services: Optional[List[str]]
    ) -> Optional[float]:
        """Calculate service similarity score using LLM"""
        if not user_services:
            return None
        
        try:
            prompt = self._build_similarity_prompt(profile, user_services)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at assessing business service similarity. Score how similar a profile's services are to given services."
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
            return float(result.get("similarity_score", 50))
            
        except Exception as e:
            print(f"Error calculating service similarity: {str(e)}")
            return None
    
    def _llm_score(self, profile: ProspectProfile) -> float:
        """LLM-based alignment scoring when no user context"""
        try:
            prompt = self._build_alignment_prompt(profile)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at assessing business alignment potential. Score profiles on their relevance to B2B opportunities."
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
            return float(result.get("alignment_score", 50))
            
        except Exception as e:
            print(f"Error in LLM alignment scoring: {str(e)}")
            return 50.0
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile"""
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
    
    def _build_similarity_prompt(
        self,
        profile: ProspectProfile,
        user_services: List[str]
    ) -> str:
        """Build prompt for service similarity"""
        text = self._get_profile_text(profile)
        
        return f"""Assess service similarity between this profile and user services.

Profile:
{text[:1000]}

User Services:
{', '.join(user_services)}

Score from 0-100 based on:
- Direct service overlap (high score)
- Complementary services (medium score)
- Unrelated services (low score)

Return JSON:
{{
    "similarity_score": 0-100
}}"""
    
    def _build_alignment_prompt(self, profile: ProspectProfile) -> str:
        """Build prompt for general alignment"""
        text = self._get_profile_text(profile)
        
        return f"""Score this profile on business alignment potential for B2B opportunities.

Profile:
{text[:1000]}

Score from 0-100 based on relevance to B2B SaaS and business services.

Return JSON:
{{
    "alignment_score": 0-100
}}"""

