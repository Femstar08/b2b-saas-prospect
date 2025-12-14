"""
Overall score calculator for ProspectMatcherUK.
Calculates weighted composite score with boosts.
"""
from database.prospect_models import ProspectProfile, ProfileScores


class OverallScorer:
    """Agent that calculates overall score"""
    
    def calculate_overall_score(self, profile: ProspectProfile) -> float:
        """
        Calculate overall score using weighted components and boosts.
        
        Args:
            profile: ProspectProfile to score
        
        Returns:
            Overall score from 0-100
        """
        # Use the ProfileScores model's calculate_overall_score method
        return profile.scores.calculate_overall_score()
    
    def should_retain_profile(self, profile: ProspectProfile) -> bool:
        """
        Determine if profile should be retained regardless of overall_score.
        
        Args:
            profile: ProspectProfile to check
        
        Returns:
            True if profile should be retained
        """
        relationship_tags = profile.classification.relationship_tags
        
        # Always retain these relationship types
        retain_tags = [
            "investor_candidate",
            "helper_expert",
            "question_asker"  # Added per Requirement 15
        ]
        
        return any(tag in relationship_tags for tag in retain_tags)

