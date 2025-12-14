"""
Twitter/X crawler for ProspectMatcherUK.
"""
import os
import httpx
from typing import List, Optional, Dict, Any
from datetime import datetime
from database.prospect_models import ProspectProfile, Platform, ContentSample
from utils.question_detector import QuestionDetector


class TwitterCrawler:
    """Twitter/X crawler for prospect discovery"""
    
    def __init__(self):
        self.bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
        self.base_url = "https://api.twitter.com/2"
        self.question_detector = QuestionDetector()
    
    def search_prospects(
        self,
        keywords: List[str],
        country_filter: Optional[str] = None,
        max_results: int = 100
    ) -> List[ProspectProfile]:
        """
        Search for prospects on Twitter/X matching keywords.
        
        Args:
            keywords: List of keywords to search for
            country_filter: Country filter (e.g., "UK")
            max_results: Maximum number of profiles to return
        
        Returns:
            List of ProspectProfile objects
        """
        if not self.bearer_token:
            print("Warning: TWITTER_BEARER_TOKEN not set, skipping Twitter search")
            return []
        
        profiles = []
        
        for keyword in keywords:
            try:
                # Build search query with question patterns prioritized
                query = f"{keyword} (how do I OR how to OR need help OR can anyone recommend OR looking for)"
                
                if country_filter:
                    query += f" (UK OR United Kingdom OR {country_filter})"
                
                # Search tweets
                tweets = self._search_tweets(query, max_results // len(keywords))
                
                for tweet in tweets:
                    if len(profiles) >= max_results:
                        break
                    
                    profile = self._extract_profile_from_tweet(tweet, keyword, country_filter)
                    if profile:
                        profiles.append(profile)
                        
            except Exception as e:
                print(f"Error searching Twitter for '{keyword}': {str(e)}")
                continue
        
        return profiles[:max_results]
    
    def _search_tweets(self, query: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """Search tweets using Twitter API v2"""
        try:
            headers = {
                "Authorization": f"Bearer {self.bearer_token}"
            }
            
            params = {
                "query": query,
                "max_results": min(max_results, 100),
                "tweet.fields": "created_at,author_id,public_metrics",
                "expansions": "author_id",
                "user.fields": "name,username,description,location,public_metrics"
            }
            
            response = httpx.get(
                f"{self.base_url}/tweets/search/recent",
                headers=headers,
                params=params,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                tweets = data.get("data", [])
                users = {user["id"]: user for user in data.get("includes", {}).get("users", [])}
                
                # Enrich tweets with user data
                for tweet in tweets:
                    author_id = tweet.get("author_id")
                    if author_id and author_id in users:
                        tweet["author"] = users[author_id]
                
                return tweets
            else:
                print(f"Twitter API error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error searching Twitter: {str(e)}")
            return []
    
    def _extract_profile_from_tweet(
        self,
        tweet: Dict[str, Any],
        keyword: str,
        country_filter: Optional[str]
    ) -> Optional[ProspectProfile]:
        """Extract prospect profile from tweet"""
        try:
            author = tweet.get("author")
            if not author:
                return None
            
            # Check if tweet contains question
            tweet_text = tweet.get("text", "")
            is_question = self.question_detector.contains_question(tweet_text)
            
            # Check country filter
            if country_filter:
                location = author.get("location", "").lower()
                if country_filter.upper() == "UK" and "uk" not in location and "united kingdom" not in location:
                    # Still include if keyword suggests UK context
                    if not any(uk_term in tweet_text.lower() for uk_term in ["uk", "britain", "england"]):
                        return None
            
            # Extract content sample
            content_samples = [ContentSample(
                text=tweet_text,
                date=tweet.get("created_at"),
                engagement=tweet.get("public_metrics", {}).get("like_count", 0)
            )]
            
            metrics = author.get("public_metrics", {})
            
            profile = ProspectProfile(
                name=author.get("name"),
                username=author.get("username"),
                profile_url=f"https://twitter.com/{author.get('username')}",
                platform=Platform.X,
                location=author.get("location"),
                bio=author.get("description"),
                followers_count=metrics.get("followers_count", 0),
                recent_content_sample=content_samples,
                country_filter=country_filter,
                data_source_run_id=f"twitter_{tweet.get('id')}"
            )
            
            return profile
            
        except Exception as e:
            print(f"Error extracting profile from tweet: {str(e)}")
            return None

