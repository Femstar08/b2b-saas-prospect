"""
Potential tier classification agent for ProspectMatcherUK.
"""
import os
from typing import Optional, List
from openai import OpenAI
from database.prospect_models import ProspectProfile, PotentialTier


class PotentialClassifier:
    """Agent that classifies profiles by growth potential"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def classify_potential_tier(
        self,
        profile: ProspectProfile,
        user_themes: Optional[List[str]] = None
    ) -> PotentialTier:
        """
        Classify profile into potential tier.
        
        Args:
            profile: ProspectProfile to classify
            user_themes: User's business themes for overlap detection
        
        Returns:
            PotentialTier enum value
        """
        # Rule-based classification
        rule_based = self._rule_based_classification(profile, user_themes)
        if rule_based:
            return rule_based
        
        # LLM classification
        return self._llm_classification(profile, user_themes)
    
    def _rule_based_classification(
        self,
        profile: ProspectProfile,
        user_themes: Optional[List[str]]
    ) -> Optional[PotentialTier]:
        """Rule-based potential tier classification"""
        # High potential indicators
        high_potential_indicators = [
            len(profile.recent_content_sample) >= 5,  # Consistent posting
            profile.followers_count > 10000,  # Growing audience
            any("scaling" in content.text.lower() or "growth" in content.text.lower() 
                for content in profile.recent_content_sample[:3])
        ]
        
        if user_themes:
            text = self._get_profile_text(profile).lower()
            theme_overlap = any(theme.lower() in text for theme in user_themes)
            high_potential_indicators.append(theme_overlap)
        
        if any(high_potential_indicators):
            return PotentialTier.HIGH_POTENTIAL
        
        # Medium potential indicators
        medium_potential_indicators = [
            len(profile.recent_content_sample) >= 2,
            profile.followers_count > 1000
        ]
        
        if any(medium_potential_indicators):
            return PotentialTier.MEDIUM_POTENTIAL
        
        # Low potential
        if len(profile.recent_content_sample) == 0 and profile.followers_count < 100:
            return PotentialTier.LOW_POTENTIAL
        
        return None
    
    def _llm_classification(
        self,
        profile: ProspectProfile,
        user_themes: Optional[List[str]]
    ) -> PotentialTier:
        """LLM-based potential tier classification"""
        try:
            prompt = self._build_classification_prompt(profile, user_themes)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at assessing growth potential. Classify profiles based on activity, trajectory, and relevance."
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
            tier_str = result.get("potential_tier", "low_potential")
            
            return PotentialTier(tier_str)
            
        except Exception as e:
            print(f"Error in LLM potential classification: {str(e)}")
            return PotentialTier.LOW_POTENTIAL
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile for analysis"""
        parts = []
        if profile.headline:
            parts.append(profile.headline)
        if profile.bio:
            parts.append(profile.bio)
        for content in profile.recent_content_sample[:5]:
            parts.append(content.text)
        return " ".join(parts)
    
    def _build_classification_prompt(
        self,
        profile: ProspectProfile,
        user_themes: Optional[List[str]]
    ) -> str:
        """Build prompt for potential classification"""
        text = self._get_profile_text(profile)
        user_context = f"\nUser Themes: {', '.join(user_themes)}" if user_themes else ""
        
        return f"""Classify this profile into a potential tier based on growth trajectory and activity.

Profile Information:
- Headline: {profile.headline or 'N/A'}
- Bio: {profile.bio or 'N/A'}
- Followers: {profile.followers_count}
- Recent Content Samples: {len(profile.recent_content_sample)}
{user_context}

Profile Text:
{text[:1000]}

Potential Tiers:
- high_potential: Posts consistently, builds products, discusses scaling/growth, strong overlap with user themes
- medium_potential: Some activity in relevant domains but not frequent
- low_potential: Sparse information, irrelevant topics, no clear builder or entrepreneur signals

Return your response as JSON with this exact key:
{{
    "potential_tier": "high_potential" | "medium_potential" | "low_potential"
}}"""

