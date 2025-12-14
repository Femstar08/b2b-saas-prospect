"""
Question quality scoring agent for ProspectMatcherUK.
Scores questions based on specificity, detail length, and clarity (0-100).
"""
from typing import List
from database.prospect_models import ProspectProfile, ContentSample
from utils.question_detector import QuestionDetector


class QuestionQualityScorer:
    """Agent that scores question quality"""
    
    def __init__(self):
        self.question_detector = QuestionDetector()
    
    def score_quality(self, profile: ProspectProfile) -> float:
        """
        Score question quality based on specificity, detail, and clarity.
        
        Args:
            profile: ProspectProfile to score
        
        Returns:
            Score from 0-100
        """
        # Extract all questions from content
        questions = self._extract_questions(profile)
        
        if not questions:
            return 0.0
        
        # Score each question and take average
        scores = []
        for question in questions:
            score = self._score_single_question(question)
            scores.append(score)
        
        return sum(scores) / len(scores) if scores else 0.0
    
    def _extract_questions(self, profile: ProspectProfile) -> List[str]:
        """Extract questions from profile content"""
        questions = []
        
        # Check bio
        if profile.bio and self.question_detector.contains_question(profile.bio):
            questions.append(profile.bio)
        
        # Check content samples
        for content in profile.recent_content_sample:
            if self.question_detector.contains_question(content.text):
                questions.append(content.text)
        
        return questions
    
    def _score_single_question(self, question: str) -> float:
        """Score a single question"""
        if not question:
            return 0.0
        
        score = 0.0
        
        # Length score (longer = more detailed)
        length = len(question)
        if length > 500:
            score += 30
        elif length > 200:
            score += 20
        elif length > 100:
            score += 10
        
        # Specificity indicators
        specificity_keywords = [
            "specific", "exactly", "precisely", "detailed", "comprehensive",
            "budget", "timeline", "requirements", "needs", "looking for"
        ]
        specificity_count = sum(1 for kw in specificity_keywords if kw in question.lower())
        score += min(30, specificity_count * 10)
        
        # Clarity indicators (question structure)
        if "?" in question:
            score += 20
        
        # Has context (mentions situation or problem)
        context_keywords = [
            "because", "since", "due to", "problem", "issue", "challenge",
            "situation", "currently", "trying to"
        ]
        context_count = sum(1 for kw in context_keywords if kw in question.lower())
        score += min(20, context_count * 5)
        
        return min(100, score)

