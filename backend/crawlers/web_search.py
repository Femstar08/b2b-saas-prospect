"""
Web search crawler for ProspectMatcherUK using Serper.dev.
"""
import os
import httpx
from typing import List, Optional, Dict
from database.prospect_models import ProspectProfile, Platform, ContentSample


class WebSearchCrawler:
    """Web search crawler for general prospect discovery"""
    
    def __init__(self):
        self.api_key = os.getenv("SERPER_API_KEY")
        self.base_url = "https://google.serper.dev/search"
    
    def search_prospects(
        self,
        keywords: List[str],
        country_filter: Optional[str] = None,
        max_results: int = 100
    ) -> List[ProspectProfile]:
        """
        Search for prospects via web search.
        
        Args:
            keywords: List of keywords to search for
            country_filter: Country filter (e.g., "UK")
            max_results: Maximum number of profiles to return
        
        Returns:
            List of ProspectProfile objects
        """
        if not self.api_key:
            print("Warning: SERPER_API_KEY not set, skipping web search")
            return []
        
        profiles = []
        
        for keyword in keywords:
            try:
                query = keyword
                if country_filter:
                    query += f" {country_filter}"
                
                results = self._search_web(query, max_results // len(keywords))
                
                for result in results:
                    if len(profiles) >= max_results:
                        break
                    
                    profile = self._extract_profile_from_result(result, keyword, country_filter)
                    if profile:
                        profiles.append(profile)
                        
            except Exception as e:
                print(f"Error searching web for '{keyword}': {str(e)}")
                continue
        
        return profiles[:max_results]
    
    def _search_web(self, query: str, max_results: int = 50) -> List[Dict]:
        """Search web using Serper.dev"""
        try:
            response = httpx.post(
                self.base_url,
                headers={
                    "X-API-KEY": self.api_key,
                    "Content-Type": "application/json"
                },
                json={
                    "q": query,
                    "num": min(max_results, 10)
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("organic", [])
            else:
                print(f"Web search API error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error searching web: {str(e)}")
            return []
    
    def _extract_profile_from_result(
        self,
        result: Dict,
        keyword: str,
        country_filter: Optional[str]
    ) -> Optional[ProspectProfile]:
        """Extract prospect profile from web search result"""
        try:
            # Extract basic info from search result
            title = result.get("title", "")
            snippet = result.get("snippet", "")
            link = result.get("link", "")
            
            # Try to extract profile info from URL
            # This is basic - could be enhanced with more parsing
            profile = ProspectProfile(
                name=title.split(" - ")[0] if " - " in title else title,
                profile_url=link,
                platform=Platform.WEB,
                bio=snippet,
                recent_content_sample=[ContentSample(
                    text=snippet,
                    url=link
                )],
                country_filter=country_filter,
                data_source_run_id=f"web_{hash(link)}"
            )
            
            return profile
            
        except Exception as e:
            print(f"Error extracting profile from web result: {str(e)}")
            return None

