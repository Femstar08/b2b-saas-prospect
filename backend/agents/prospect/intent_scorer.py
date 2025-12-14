"""
Intent scoring agent for ProspectMatcherUK.
Scores profiles based on urgency, budget, timelines, and professional-seeking language.
"""
from database.prospect_models import ProspectProfile
from utils.intent_analyzer import IntentAnalyzer


class IntentScorer:
    """Agent that scores intent signals"""
    
    def __init__(self):
        self.intent_analyzer = IntentAnalyzer()
    
    def score_intent(self, profile: ProspectProfile) -> float:
        """
        Score intent based on urgency, budget, timelines, and professional-seeking.
        
        Args:
            profile: ProspectProfile to score
        
        Returns:
            Score from 0-100
        """
        # Combine all text from profile
        text = self._get_profile_text(profile)
        
        if not text:
            return 0.0
        
        # Use intent analyzer
        intent_data = self.intent_analyzer.calculate_intent_score(text, length_bonus=True)
        
        return intent_data['intent_score']
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile"""
        parts = []
        if profile.bio:
            parts.append(profile.bio)
        for content in profile.recent_content_sample:
            parts.append(content.text)
        return " ".join(parts)

