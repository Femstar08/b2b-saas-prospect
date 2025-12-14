"""
Technical synergy scoring agent for ProspectMatcherUK.
Scores profiles on complementary technical skills (0-100).
"""
import os
from openai import OpenAI
from typing import List, Optional
from database.prospect_models import ProspectProfile


class TechnicalSynergyScorer:
    """Agent that scores technical synergy"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def score_synergy(
        self,
        profile: ProspectProfile,
        user_tech_stack: Optional[List[str]] = None
    ) -> float:
        """
        Score technical synergy based on complementary technical skills.
        
        Args:
            profile: ProspectProfile to score
            user_tech_stack: User's technology stack
        
        Returns:
            Score from 0-100
        """
        # Check if profile has technical indicators
        has_technical = self._has_technical_indicators(profile)
        if not has_technical:
            return 0.0
        
        # If user tech stack provided, calculate complementarity
        if user_tech_stack:
            return self._calculate_complementarity(profile, user_tech_stack)
        
        # Otherwise, use LLM to assess technical synergy potential
        return self._llm_score(profile)
    
    def _has_technical_indicators(self, profile: ProspectProfile) -> bool:
        """Check if profile has technical indicators"""
        text = self._get_profile_text(profile).lower()
        role_tags = profile.classification.role_tags
        
        technical_keywords = [
            "developer", "engineer", "programmer", "coder", "software",
            "technical", "tech", "coding", "programming", "api", "backend",
            "frontend", "full-stack", "data", "ai", "ml", "algorithm"
        ]
        
        has_keywords = any(kw in text for kw in technical_keywords)
        has_technical_role = "technical_builder" in role_tags
        
        return has_keywords or has_technical_role
    
    def _calculate_complementarity(
        self,
        profile: ProspectProfile,
        user_tech_stack: List[str]
    ) -> float:
        """Calculate complementarity score using LLM"""
        try:
            prompt = self._build_complementarity_prompt(profile, user_tech_stack)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at assessing technical complementarity. Score how well technical skills complement each other."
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
            return float(result.get("synergy_score", 50))
            
        except Exception as e:
            print(f"Error calculating technical complementarity: {str(e)}")
            return 50.0
    
    def _llm_score(self, profile: ProspectProfile) -> float:
        """LLM-based technical synergy scoring"""
        try:
            prompt = self._build_synergy_prompt(profile)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at assessing technical synergy potential. Score profiles on their technical collaboration value."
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
            return float(result.get("synergy_score", 50))
            
        except Exception as e:
            print(f"Error in LLM technical synergy scoring: {str(e)}")
            return 50.0
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile"""
        parts = []
        if profile.headline:
            parts.append(profile.headline)
        if profile.bio:
            parts.append(profile.bio)
        for content in profile.recent_content_sample[:3]:
            parts.append(content.text)
        return " ".join(parts)
    
    def _build_complementarity_prompt(
        self,
        profile: ProspectProfile,
        user_tech_stack: List[str]
    ) -> str:
        """Build prompt for complementarity"""
        text = self._get_profile_text(profile)
        
        return f"""Assess technical complementarity between this profile and user tech stack.

Profile:
{text[:1000]}

User Tech Stack:
{', '.join(user_tech_stack)}

Score from 0-100 based on:
- Complementary skills (high score)
- Overlapping skills (medium score)
- Unrelated skills (low score)

Return JSON:
{{
    "synergy_score": 0-100
}}"""
    
    def _build_synergy_prompt(self, profile: ProspectProfile) -> str:
        """Build prompt for general synergy"""
        text = self._get_profile_text(profile)
        
        return f"""Score this profile on technical synergy potential for collaboration.

Profile:
{text[:1000]}

Score from 0-100 based on technical collaboration value.

Return JSON:
{{
    "synergy_score": 0-100
}}"""

