"""
Decision stage scoring agent for ProspectMatcherUK.
Scores profiles on decision stage: research (30), comparison (60), ready to act (90), actively seeking (100).
"""
from database.prospect_models import ProspectProfile
from utils.intent_analyzer import IntentAnalyzer


class DecisionStageScorer:
    """Agent that scores decision stage"""
    
    def __init__(self):
        self.intent_analyzer = IntentAnalyzer()
    
    def score_decision_stage(self, profile: ProspectProfile) -> float:
        """
        Score decision stage.
        
        Args:
            profile: ProspectProfile to score
        
        Returns:
            Score: research (30), comparison (60), ready to act (90), actively seeking (100)
        """
        # Combine all text from profile
        text = self._get_profile_text(profile)
        
        if not text:
            return 0.0
        
        # Use intent analyzer
        return self.intent_analyzer.calculate_decision_stage_score(text)
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile"""
        parts = []
        if profile.bio:
            parts.append(profile.bio)
        for content in profile.recent_content_sample:
            parts.append(content.text)
        return " ".join(parts)

