"""
Help seeking scoring agent for ProspectMatcherUK.
Scores profiles based on question frequency, engagement with answers, follow-up questions, and mentions of failed attempts.
"""
from database.prospect_models import ProspectProfile
from utils.question_detector import QuestionDetector


class HelpSeekingScorer:
    """Agent that scores help-seeking behavior"""
    
    def __init__(self):
        self.question_detector = QuestionDetector()
    
    def score_help_seeking(self, profile: ProspectProfile) -> float:
        """
        Score help-seeking behavior based on question frequency and engagement.
        
        Args:
            profile: ProspectProfile to score
        
        Returns:
            Score from 0-100
        """
        score = 0.0
        
        # Count questions in content
        question_count = 0
        for content in profile.recent_content_sample:
            if self.question_detector.contains_question(content.text):
                question_count += 1
        
        # Question frequency score (0-40 points)
        if question_count >= 5:
            score += 40
        elif question_count >= 3:
            score += 30
        elif question_count >= 2:
            score += 20
        elif question_count >= 1:
            score += 10
        
        # Engagement indicators (0-30 points)
        engagement_keywords = [
            "follow-up", "still need", "anyone else", "additional help",
            "more information", "clarify", "another question"
        ]
        text = self._get_profile_text(profile).lower()
        engagement_count = sum(1 for kw in engagement_keywords if kw in text)
        score += min(30, engagement_count * 10)
        
        # Failed attempts mentions (0-30 points)
        failed_keywords = [
            "tried", "attempted", "didn't work", "unsuccessful",
            "no luck", "can't find", "struggling", "stuck"
        ]
        failed_count = sum(1 for kw in failed_keywords if kw in text)
        score += min(30, failed_count * 10)
        
        return min(100, score)
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile"""
        parts = []
        if profile.bio:
            parts.append(profile.bio)
        for content in profile.recent_content_sample:
            parts.append(content.text)
        return " ".join(parts)

