"""
Openness scoring agent for ProspectMatcherUK.
Scores profiles on openness to collaboration (0-100) and assigns tag.
"""
import os
from openai import OpenAI
from database.prospect_models import ProspectProfile, OpennessTag


class OpennessScorer:
    """Agent that scores profiles on openness to collaboration"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def score_openness(self, profile: ProspectProfile) -> tuple:
        """
        Score profile on openness to collaboration.
        
        Args:
            profile: ProspectProfile to score
        
        Returns:
            Tuple of (score 0-100, OpennessTag)
        """
        # First, use rule-based scoring
        rule_score, rule_tag = self._rule_based_scoring(profile)
        
        # Then, use LLM for nuanced scoring
        llm_score, llm_tag = self._llm_scoring(profile)
        
        # Combine scores (weighted average)
        final_score = (rule_score * 0.4) + (llm_score * 0.6)
        
        # Determine tag based on score
        if final_score >= 70:
            tag = OpennessTag.OPEN
        elif final_score >= 40:
            tag = OpennessTag.NEUTRAL
        elif final_score > 0:
            tag = OpennessTag.CLOSED
        else:
            tag = OpennessTag.UNKNOWN
        
        return final_score, tag
    
    def _rule_based_scoring(self, profile: ProspectProfile) -> tuple:
        """Rule-based openness scoring"""
        text = self._get_profile_text(profile).lower()
        score = 50.0  # Start neutral
        
        # Open indicators
        open_indicators = [
            "open to collaboration",
            "let's connect",
            "dm me",
            "looking to partner",
            "seeking co-founder",
            "open to partnerships",
            "collab",
            "joint venture"
        ]
        open_count = sum(1 for indicator in open_indicators if indicator in text)
        if open_count > 0:
            score += min(30, open_count * 10)
            return min(100, score), OpennessTag.OPEN
        
        # Neutral indicators (active networker)
        neutral_indicators = [
            "podcast",
            "event",
            "speaking",
            "guest",
            "interview"
        ]
        neutral_count = sum(1 for indicator in neutral_indicators if indicator in text)
        if neutral_count > 0 and len(profile.recent_content_sample) > 3:
            score += 10
            return min(100, score), OpennessTag.NEUTRAL
        
        # Closed indicators
        closed_indicators = [
            "not open",
            "not looking",
            "not interested",
            "corporate employee"
        ]
        closed_count = sum(1 for indicator in closed_indicators if indicator in text)
        if closed_count > 0:
            score -= 30
            return max(0, score), OpennessTag.CLOSED
        
        # Unknown if no data
        if not text or len(text) < 50:
            return 0.0, OpennessTag.UNKNOWN
        
        return score, OpennessTag.NEUTRAL
    
    def _llm_scoring(self, profile: ProspectProfile) -> tuple:
        """LLM-based openness scoring"""
        try:
            prompt = self._build_scoring_prompt(profile)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at assessing collaboration openness. Score profiles on their receptiveness to partnerships and connections."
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
            score = float(result.get("openness_score", 50))
            tag_str = result.get("openness_tag", "neutral")
            
            return score, OpennessTag(tag_str)
            
        except Exception as e:
            print(f"Error in LLM openness scoring: {str(e)}")
            return 50.0, OpennessTag.NEUTRAL
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile for analysis"""
        parts = []
        if profile.bio:
            parts.append(profile.bio)
        # Check pinned posts or recent content
        for content in profile.recent_content_sample[:3]:
            parts.append(content.text)
        return " ".join(parts)
    
    def _build_scoring_prompt(self, profile: ProspectProfile) -> str:
        """Build prompt for openness scoring"""
        text = self._get_profile_text(profile)
        
        return f"""Score this profile on openness to collaboration.

Profile Information:
- Bio: {profile.bio or 'N/A'}
- Recent Content: {len(profile.recent_content_sample)} samples

Profile Text:
{text[:1000]}

Scoring Guidelines:
- 70-100 (open): Bio or pinned posts contain "open to collaboration", "let's connect", "DM me", "looking to partner", "seeking co-founder"
- 40-70 (neutral): No explicit collaboration signal but active networker with podcasts, events, or existing collaborations
- 0-40 (closed): Explicitly states not being open or corporate employee with no outward-facing activity
- 0 (unknown): Too little data to determine

Return your response as JSON with these exact keys:
{{
    "openness_score": 0-100,
    "openness_tag": "open" | "neutral" | "closed" | "unknown"
}}"""

