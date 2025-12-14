"""
ResearchAgent: Uses web search API to gather insights about the extracted idea.
"""
import os
import httpx
from typing import List, Dict, Any, Optional
from database.models import ExtractedIdea, ResearchResult


class ResearchAgent:
    """Agent that researches ideas using web search"""
    
    def __init__(self):
        self.api_key = os.getenv("SERPER_API_KEY")
        self.base_url = "https://google.serper.dev/search"
    
    def research_idea(self, idea: ExtractedIdea) -> ResearchResult:
        """
        Research an idea using web search API.
        
        Args:
            idea: ExtractedIdea object
        
        Returns:
            ResearchResult with sources and insights
        """
        if not self.api_key:
            print("Warning: SERPER_API_KEY not set, skipping research")
            return ResearchResult()
        
        search_query = f"{idea.idea_title} {idea.core_value_proposition or ''} B2B SaaS"
        
        try:
            response = httpx.post(
                self.base_url,
                headers={
                    "X-API-KEY": self.api_key,
                    "Content-Type": "application/json"
                },
                json={
                    "q": search_query,
                    "num": 5
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_search_results(data, idea)
            else:
                print(f"Search API error: {response.status_code}")
                return ResearchResult()
                
        except Exception as e:
            print(f"Error in ResearchAgent: {str(e)}")
            return ResearchResult()
    
    def _parse_search_results(
        self,
        search_data: Dict[str, Any],
        idea: ExtractedIdea
    ) -> ResearchResult:
        """Parse search results into ResearchResult"""
        sources = []
        insights = []
        
        # Extract organic results
        organic_results = search_data.get("organic", [])
        for result in organic_results[:5]:
            source = {
                "title": result.get("title", ""),
                "link": result.get("link", ""),
                "snippet": result.get("snippet", "")
            }
            sources.append(source)
            insights.append(f"{source['title']}: {source['snippet']}")
        
        # Extract answer box if available
        answer_box = search_data.get("answerBox", {})
        if answer_box:
            answer_text = answer_box.get("answer") or answer_box.get("snippet", "")
            if answer_text:
                insights.insert(0, f"Key Insight: {answer_text}")
        
        # Extract knowledge graph
        knowledge_graph = search_data.get("knowledgeGraph", {})
        market_size = None
        if knowledge_graph:
            description = knowledge_graph.get("description", "")
            if description:
                insights.append(f"Market Context: {description}")
        
        return ResearchResult(
            sources=sources,
            insights=insights[:5],  # Top 5 insights
            market_size_indicators=market_size,
            competitor_mentions=self._extract_competitor_mentions(organic_results)
        )
    
    def _extract_competitor_mentions(self, results: List[Dict[str, Any]]) -> Optional[str]:
        """Extract competitor mentions from search results"""
        competitors = []
        for result in results:
            snippet = result.get("snippet", "").lower()
            title = result.get("title", "").lower()
            
            # Look for competitor indicators
            competitor_keywords = ["competitor", "alternative", "vs", "compared to", "similar to"]
            if any(keyword in snippet or keyword in title for keyword in competitor_keywords):
                competitors.append(result.get("title", ""))
        
        return ", ".join(competitors[:3]) if competitors else None

