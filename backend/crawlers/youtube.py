"""
YouTube crawler for ProspectMatcherUK - extracts commenters asking questions.
"""
import os
import httpx
from typing import List, Optional, Dict, Any
from datetime import datetime
from database.prospect_models import ProspectProfile, Platform, ContentSample
from utils.question_detector import QuestionDetector


class YouTubeCrawler:
    """YouTube crawler for prospect discovery via comments"""
    
    def __init__(self):
        self.api_key = os.getenv("YOUTUBE_API_KEY")
        self.base_url = "https://www.googleapis.com/youtube/v3"
        self.question_detector = QuestionDetector()
    
    def search_prospects(
        self,
        keywords: List[str],
        country_filter: Optional[str] = None,
        max_results: int = 100
    ) -> List[ProspectProfile]:
        """
        Search for prospects on YouTube by analyzing comments on relevant videos.
        
        Args:
            keywords: List of keywords to search for
            country_filter: Country filter (e.g., "UK")
            max_results: Maximum number of profiles to return
        
        Returns:
            List of ProspectProfile objects
        """
        if not self.api_key:
            print("Warning: YOUTUBE_API_KEY not set, skipping YouTube search")
            return []
        
        profiles = []
        
        # UK finance/property channels
        uk_channels = [
            "property investment uk",
            "uk personal finance",
            "uk accounting",
            "uk property"
        ] if country_filter == "UK" else []
        
        for keyword in keywords:
            try:
                # Search for relevant videos
                videos = self._search_videos(f"{keyword} {' '.join(uk_channels)}", max_results=20)
                
                for video in videos:
                    if len(profiles) >= max_results:
                        break
                    
                    # Get comments with questions
                    commenters = self._get_question_commenters(video["id"], keyword, country_filter)
                    profiles.extend(commenters[:max_results // len(keywords)])
                    
            except Exception as e:
                print(f"Error searching YouTube for '{keyword}': {str(e)}")
                continue
        
        return profiles[:max_results]
    
    def _search_videos(self, query: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """Search for videos matching query"""
        try:
            params = {
                "part": "snippet",
                "q": query,
                "type": "video",
                "maxResults": max_results,
                "key": self.api_key,
                "order": "relevance"
            }
            
            response = httpx.get(
                f"{self.base_url}/search",
                params=params,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("items", [])
            else:
                print(f"YouTube API error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error searching YouTube videos: {str(e)}")
            return []
    
    def _get_question_commenters(
        self,
        video_id: str,
        keyword: str,
        country_filter: Optional[str]
    ) -> List[ProspectProfile]:
        """Get commenters who asked questions on a video"""
        profiles = []
        
        try:
            params = {
                "part": "snippet",
                "videoId": video_id,
                "maxResults": 100,
                "key": self.api_key,
                "order": "relevance"
            }
            
            response = httpx.get(
                f"{self.base_url}/commentThreads",
                params=params,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                comments = data.get("items", [])
                
                for item in comments:
                    comment = item.get("snippet", {}).get("topLevelComment", {}).get("snippet", {})
                    comment_text = comment.get("textDisplay", "")
                    
                    # Check if comment contains question
                    if self.question_detector.contains_question(comment_text):
                        author = comment.get("authorDisplayName")
                        author_channel_id = comment.get("authorChannelId", {}).get("value")
                        
                        if author and author_channel_id:
                            profile = ProspectProfile(
                                name=author,
                                username=author,
                                profile_url=f"https://youtube.com/channel/{author_channel_id}",
                                platform=Platform.YOUTUBE,
                                recent_content_sample=[ContentSample(
                                    text=comment_text,
                                    date=comment.get("publishedAt"),
                                    engagement=comment.get("likeCount", 0)
                                )],
                                country_filter=country_filter,
                                data_source_run_id=f"youtube_{video_id}_{comment.get('id')}"
                            )
                            profiles.append(profile)
            
        except Exception as e:
            print(f"Error getting YouTube comments for video {video_id}: {str(e)}")
        
        return profiles

