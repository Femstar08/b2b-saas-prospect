"""
Question detection utility for identifying help-seeking content.
"""
import re
from typing import List, Dict, Any, Optional


class QuestionDetector:
    """Detects questions and help-seeking patterns in text"""
    
    # Question patterns
    QUESTION_PATTERNS = [
        r"how\s+do\s+I",
        r"how\s+to",
        r"need\s+help\s+with",
        r"can\s+anyone\s+recommend",
        r"advice\s+on",
        r"looking\s+for",
        r"should\s+I",
        r"what\s+should",
        r"where\s+can\s+I",
        r"when\s+should",
        r"why\s+does",
        r"could\s+anyone",
        r"would\s+anyone",
        r"seeking\s+advice",
        r"need\s+a",
        r"find\s+an?",
        r"recommend\s+a",
        r"looking\s+to\s+hire",
        r"need\s+professional",
        r"find\s+a\s+(?:accountant|financial\s+advisor|lawyer|consultant)"
    ]
    
    # Question words
    QUESTION_WORDS = [
        "how", "what", "where", "when", "why", "should", "can", "could", 
        "would", "will", "is", "are", "does", "do", "did"
    ]
    
    # Help-seeking phrases
    HELP_SEEKING_PHRASES = [
        "need help",
        "looking for",
        "can anyone",
        "advice on",
        "recommend",
        "suggestion",
        "tips",
        "guidance",
        "seeking",
        "want to know",
        "trying to find",
        "need assistance",
        "looking to hire",
        "find a",
        "need a professional"
    ]
    
    def __init__(self):
        self.question_patterns_compiled = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.QUESTION_PATTERNS
        ]
    
    def contains_question(self, text: str) -> bool:
        """
        Check if text contains a question.
        
        Args:
            text: Text to analyze
        
        Returns:
            True if question detected
        """
        if not text:
            return False
        
        text_lower = text.lower()
        
        # Check for question mark
        if "?" in text:
            return True
        
        # Check question patterns
        for pattern in self.question_patterns_compiled:
            if pattern.search(text):
                return True
        
        # Check for question words at start of sentences
        sentences = re.split(r'[.!?]\s+', text)
        for sentence in sentences:
            words = sentence.strip().split()
            if words and words[0].lower() in self.QUESTION_WORDS:
                return True
        
        return False
    
    def contains_help_seeking(self, text: str) -> bool:
        """
        Check if text contains help-seeking language.
        
        Args:
            text: Text to analyze
        
        Returns:
            True if help-seeking detected
        """
        if not text:
            return False
        
        text_lower = text.lower()
        
        for phrase in self.HELP_SEEKING_PHRASES:
            if phrase in text_lower:
                return True
        
        return False
    
    def is_question_post(self, title: str, content: Optional[str] = None) -> bool:
        """
        Determine if a post is a question (for Reddit/Quora).
        
        Args:
            title: Post title
            content: Optional post content
        
        Returns:
            True if post appears to be a question
        """
        # Check title
        if self.contains_question(title):
            return True
        
        # Check for question mark in title
        if "?" in title:
            return True
        
        # Check content if provided
        if content and self.contains_question(content):
            return True
        
        return False
    
    def extract_question_indicators(self, text: str) -> Dict[str, Any]:
        """
        Extract detailed question indicators from text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with question indicators
        """
        if not text:
            return {
                'has_question_mark': False,
                'has_question_pattern': False,
                'has_question_word': False,
                'has_help_seeking': False,
                'question_count': 0
            }
        
        has_question_mark = "?" in text
        has_question_pattern = any(
            pattern.search(text) for pattern in self.question_patterns_compiled
        )
        
        # Count question words
        words = text.lower().split()
        question_word_count = sum(1 for word in words if word in self.QUESTION_WORDS)
        has_question_word = question_word_count > 0
        
        has_help_seeking = self.contains_help_seeking(text)
        
        # Count question marks
        question_count = text.count("?")
        
        return {
            'has_question_mark': has_question_mark,
            'has_question_pattern': has_question_pattern,
            'has_question_word': has_question_word,
            'has_help_seeking': has_help_seeking,
            'question_count': question_count,
            'question_word_count': question_word_count
        }
    
    def prioritize_question_content(self, posts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Prioritize posts with questions (for Reddit/Quora).
        
        Args:
            posts: List of post dictionaries with 'title' and optionally 'content'
        
        Returns:
            Sorted list with question posts first
        """
        def question_priority(post: Dict[str, Any]) -> int:
            title = post.get('title', '')
            content = post.get('content', '')
            combined = f"{title} {content}"
            
            indicators = self.extract_question_indicators(combined)
            
            # Higher priority for more question indicators
            priority = 0
            if indicators['has_question_mark']:
                priority += 10
            if indicators['has_question_pattern']:
                priority += 8
            if indicators['has_help_seeking']:
                priority += 6
            if indicators['has_question_word']:
                priority += 4
            
            return priority
        
        return sorted(posts, key=question_priority, reverse=True)

