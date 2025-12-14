"""
Audience scoring agent for ProspectMatcherUK.
Scores profiles based on follower counts and content reach (0-100).
"""
from database.prospect_models import ProspectProfile


class AudienceScorer:
    """Agent that scores audience size and reach"""
    
    def score_audience(self, profile: ProspectProfile) -> float:
        """
        Score audience based on follower counts and content reach.
        
        Args:
            profile: ProspectProfile to score
        
        Returns:
            Score from 0-100
        """
        # Combine followers and subscribers
        total_audience = profile.followers_count + profile.subscribers_count
        
        # Score based on audience size (logarithmic scale)
        if total_audience >= 1000000:
            return 100.0
        elif total_audience >= 500000:
            return 90.0
        elif total_audience >= 100000:
            return 80.0
        elif total_audience >= 50000:
            return 70.0
        elif total_audience >= 10000:
            return 60.0
        elif total_audience >= 5000:
            return 50.0
        elif total_audience >= 1000:
            return 40.0
        elif total_audience >= 500:
            return 30.0
        elif total_audience >= 100:
            return 20.0
        elif total_audience >= 50:
            return 10.0
        else:
            return 0.0

