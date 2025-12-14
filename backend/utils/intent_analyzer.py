"""
Intent analysis utility for detecting urgency, budget, timelines, and professional-seeking language.
"""
import re
from typing import Dict, Any, Optional
from datetime import datetime


class IntentAnalyzer:
    """Analyzes content for intent signals: urgency, budget, timelines, professional-seeking"""
    
    # Urgency indicators
    URGENCY_INDICATORS = [
        r"urgent",
        r"asap",
        r"as\s+soon\s+as\s+possible",
        r"soon",
        r"quickly",
        r"this\s+week",
        r"this\s+month",
        r"immediately",
        r"right\s+away",
        r"time\s+sensitive",
        r"deadline"
    ]
    
    # Budget indicators
    BUDGET_INDICATORS = [
        r"budget",
        r"afford",
        r"willing\s+to\s+pay",
        r"looking\s+to\s+spend",
        r"cost",
        r"price",
        r"£\d+",
        r"\$\d+",
        r"\d+\s*(?:pounds?|gbp|usd|dollars?)",
        r"investment\s+of",
        r"spending\s+(?:up\s+to|around)"
    ]
    
    # Timeline indicators
    TIMELINE_INDICATORS = [
        r"by\s+next\s+month",
        r"in\s+q[1-4]",
        r"before\s+tax\s+year",
        r"by\s+end\s+of",
        r"within\s+\d+\s+(?:weeks?|months?|days?)",
        r"by\s+\d{4}",
        r"this\s+quarter",
        r"next\s+quarter"
    ]
    
    # Professional-seeking language
    PROFESSIONAL_SEEKING = [
        r"hire",
        r"looking\s+for\s+(?:a|an)",
        r"need\s+a",
        r"need\s+an",
        r"recommend\s+a",
        r"recommend\s+an",
        r"find\s+(?:a|an)\s+(?:accountant|financial\s+advisor|lawyer|consultant|professional)",
        r"looking\s+to\s+hire",
        r"seeking\s+(?:a|an)",
        r"want\s+to\s+hire",
        r"need\s+professional",
        r"professional\s+help",
        r"expert\s+advice"
    ]
    
    def __init__(self):
        self.urgency_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.URGENCY_INDICATORS
        ]
        self.budget_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.BUDGET_INDICATORS
        ]
        self.timeline_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.TIMELINE_INDICATORS
        ]
        self.professional_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.PROFESSIONAL_SEEKING
        ]
    
    def detect_urgency(self, text: str) -> Dict[str, Any]:
        """
        Detect urgency indicators in text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with urgency detection results
        """
        if not text:
            return {'has_urgency': False, 'urgency_count': 0, 'urgency_score': 0}
        
        urgency_count = sum(
            1 for pattern in self.urgency_patterns if pattern.search(text)
        )
        
        has_urgency = urgency_count > 0
        urgency_score = min(20, urgency_count * 5)  # Max 20 points
        
        return {
            'has_urgency': has_urgency,
            'urgency_count': urgency_count,
            'urgency_score': urgency_score
        }
    
    def detect_budget(self, text: str) -> Dict[str, Any]:
        """
        Detect budget mentions in text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with budget detection results
        """
        if not text:
            return {'has_budget': False, 'budget_count': 0, 'budget_score': 0}
        
        budget_count = sum(
            1 for pattern in self.budget_patterns if pattern.search(text)
        )
        
        has_budget = budget_count > 0
        budget_score = min(15, budget_count * 5)  # Max 15 points
        
        return {
            'has_budget': has_budget,
            'budget_count': budget_count,
            'budget_score': budget_score
        }
    
    def detect_timeline(self, text: str) -> Dict[str, Any]:
        """
        Detect timeline mentions in text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with timeline detection results
        """
        if not text:
            return {'has_timeline': False, 'timeline_count': 0, 'timeline_score': 0}
        
        timeline_count = sum(
            1 for pattern in self.timeline_patterns if pattern.search(text)
        )
        
        has_timeline = timeline_count > 0
        timeline_score = min(15, timeline_count * 5)  # Max 15 points
        
        return {
            'has_timeline': has_timeline,
            'timeline_count': timeline_count,
            'timeline_score': timeline_score
        }
    
    def detect_professional_seeking(self, text: str) -> Dict[str, Any]:
        """
        Detect professional-seeking language in text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with professional-seeking detection results
        """
        if not text:
            return {'has_professional_seeking': False, 'seeking_count': 0, 'seeking_score': 0}
        
        seeking_count = sum(
            1 for pattern in self.professional_patterns if pattern.search(text)
        )
        
        has_seeking = seeking_count > 0
        seeking_score = min(25, seeking_count * 8)  # Max 25 points
        
        return {
            'has_professional_seeking': has_seeking,
            'seeking_count': seeking_count,
            'seeking_score': seeking_score
        }
    
    def calculate_intent_score(self, text: str, length_bonus: bool = True) -> Dict[str, Any]:
        """
        Calculate comprehensive intent score from text.
        
        Args:
            text: Text to analyze
            length_bonus: Whether to apply length bonus (100+ chars with question mark)
        
        Returns:
            Dictionary with intent score breakdown
        """
        if not text:
            return {
                'intent_score': 0,
                'urgency_score': 0,
                'budget_score': 0,
                'timeline_score': 0,
                'professional_seeking_score': 0,
                'length_bonus': 0
            }
        
        urgency = self.detect_urgency(text)
        budget = self.detect_budget(text)
        timeline = self.detect_timeline(text)
        professional = self.detect_professional_seeking(text)
        
        # Length bonus: 15 points if > 100 chars and has question mark
        length_bonus_score = 0
        if length_bonus and len(text) > 100 and "?" in text:
            length_bonus_score = 15
        
        intent_score = (
            urgency['urgency_score'] +
            budget['budget_score'] +
            timeline['timeline_score'] +
            professional['seeking_score'] +
            length_bonus_score
        )
        
        return {
            'intent_score': min(100, intent_score),
            'urgency_score': urgency['urgency_score'],
            'budget_score': budget['budget_score'],
            'timeline_score': timeline['timeline_score'],
            'professional_seeking_score': professional['seeking_score'],
            'length_bonus': length_bonus_score,
            'has_urgency': urgency['has_urgency'],
            'has_budget': budget['has_budget'],
            'has_timeline': timeline['has_timeline'],
            'has_professional_seeking': professional['has_professional_seeking']
        }
    
    def calculate_decision_stage_score(self, text: str) -> float:
        """
        Calculate decision stage score.
        
        Args:
            text: Text to analyze
        
        Returns:
            Decision stage score: research (30), comparison (60), ready to act (90), actively seeking (100)
        """
        if not text:
            return 0.0
        
        text_lower = text.lower()
        
        # Actively seeking professional (100)
        if any(pattern.search(text) for pattern in self.professional_patterns):
            return 100.0
        
        # Ready to act (90) - has timeline and budget
        if (self.detect_timeline(text)['has_timeline'] and 
            self.detect_budget(text)['has_budget']):
            return 90.0
        
        # Comparison phase (60) - mentions multiple options or comparisons
        comparison_keywords = ["compare", "vs", "versus", "difference", "which", "better", "options"]
        if any(keyword in text_lower for keyword in comparison_keywords):
            return 60.0
        
        # Research phase (30) - just asking questions
        if "?" in text or any(word in text_lower.split()[:5] for word in ["how", "what", "where", "why"]):
            return 30.0
        
        return 0.0

