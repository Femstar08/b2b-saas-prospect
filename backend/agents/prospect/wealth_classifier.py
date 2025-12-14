"""
Wealth tier classification agent for ProspectMatcherUK.
"""
import os
from typing import Optional
from openai import OpenAI
from database.prospect_models import ProspectProfile, WealthTier


class WealthClassifier:
    """Agent that classifies profiles by wealth tier"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def classify_wealth_tier(self, profile: ProspectProfile) -> WealthTier:
        """
        Classify profile into wealth tier.
        
        Args:
            profile: ProspectProfile to classify
        
        Returns:
            WealthTier enum value
        """
        # First, use rule-based classification
        rule_based = self._rule_based_classification(profile)
        if rule_based:
            return rule_based
        
        # Then, use LLM for nuanced cases
        return self._llm_classification(profile)
    
    def _rule_based_classification(self, profile: ProspectProfile) -> Optional[WealthTier]:
        """Rule-based wealth tier classification"""
        text = self._get_profile_text(profile).lower()
        role_tags = profile.classification.role_tags
        
        # High Net Worth indicators
        high_net_worth_indicators = [
            "angel investor" in text,
            "vc" in text or "venture capital" in text,
            "fund partner" in text,
            "founder of a funded company" in text,
            "large exits" in text or "exit" in text,
            "50+ staff" in text or profile.company_size_hints and "50" in profile.company_size_hints,
            "c-suite" in text or "ceo" in text or "cto" in text,
            RelationshipTag.INVESTOR_CANDIDATE.value in profile.classification.relationship_tags
        ]
        if any(high_net_worth_indicators):
            return WealthTier.HIGH_NET_WORTH
        
        # Upper Mid indicators
        upper_mid_indicators = [
            "director" in text,
            "senior partner" in text,
            "multi-location" in text,
            profile.company_size_hints and ("10" in profile.company_size_hints or "20" in profile.company_size_hints),
            profile.followers_count > 50000
        ]
        if any(upper_mid_indicators):
            return WealthTier.UPPER_MID
        
        # Early Stage indicators
        early_stage_indicators = [
            "solo founder" in text,
            "small agency" in text,
            "pre-seed" in text,
            "side-hustler" in text,
            profile.company_size_hints and ("1" in profile.company_size_hints or "2" in profile.company_size_hints or "3" in profile.company_size_hints)
        ]
        if any(early_stage_indicators):
            return WealthTier.EARLY_STAGE_OR_EMERGING
        
        return None
    
    def _llm_classification(self, profile: ProspectProfile) -> WealthTier:
        """LLM-based wealth tier classification"""
        try:
            prompt = self._build_classification_prompt(profile)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at estimating financial capacity based on professional signals. Classify profiles into wealth tiers."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            tier_str = result.get("wealth_tier", "unknown")
            
            return WealthTier(tier_str)
            
        except Exception as e:
            print(f"Error in LLM wealth classification: {str(e)}")
            return WealthTier.UNKNOWN
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile for analysis"""
        parts = []
        if profile.headline:
            parts.append(profile.headline)
        if profile.bio:
            parts.append(profile.bio)
        if profile.company_name:
            parts.append(profile.company_name)
        if profile.company_size_hints:
            parts.append(profile.company_size_hints)
        return " ".join(parts)
    
    def _build_classification_prompt(self, profile: ProspectProfile) -> str:
        """Build prompt for wealth classification"""
        text = self._get_profile_text(profile)
        
        return f"""Classify this profile into a wealth tier based on financial capacity indicators.

Profile Information:
- Headline: {profile.headline or 'N/A'}
- Bio: {profile.bio or 'N/A'}
- Company: {profile.company_name or 'N/A'}
- Company Size Hints: {profile.company_size_hints or 'N/A'}
- Followers: {profile.followers_count}
- Role Tags: {', '.join(profile.classification.role_tags)}

Profile Text:
{text[:1000]}

Wealth Tiers:
- high_net_worth: Angel investor, VC, fund partner, founder of funded company, large exits, 50+ staff, C-suite at large firm
- upper_mid: Director, senior partner, multi-location owner, works at 10-50 staff startup, personal brand with 50k+ followers
- early_stage_or_emerging: Solo founder, small agency owner, pre-seed stage, side-hustler
- unknown: Insufficient information for classification

Return your response as JSON with this exact key:
{{
    "wealth_tier": "high_net_worth" | "upper_mid" | "early_stage_or_emerging" | "unknown"
}}"""

