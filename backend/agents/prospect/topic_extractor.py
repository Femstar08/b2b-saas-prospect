"""
Topic extraction agent for ProspectMatcherUK.
Uses NLP to extract topics from predefined list.
"""
import os
from openai import OpenAI
from typing import List
from database.prospect_models import ProspectProfile


class TopicExtractor:
    """Agent that extracts topics from profiles"""
    
    # Predefined topics
    TOPICS = [
        "AI",
        "automation",
        "Supabase",
        "Firebase",
        "app building",
        "consulting",
        "accounting",
        "property",
        "personal branding",
        "content creation",
        "coaching",
        "career support"
    ]
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def extract_topics(self, profile: ProspectProfile) -> List[str]:
        """
        Extract topics from profile using NLP.
        
        Args:
            profile: ProspectProfile to analyze
        
        Returns:
            List of detected topic strings
        """
        # First, use keyword matching
        keyword_topics = self._keyword_extraction(profile)
        
        # Then, use LLM for nuanced extraction
        llm_topics = self._llm_extraction(profile)
        
        # Combine and deduplicate
        all_topics = list(set(keyword_topics + llm_topics))
        
        return all_topics
    
    def _keyword_extraction(self, profile: ProspectProfile) -> List[str]:
        """Fast keyword-based topic extraction"""
        topics = []
        text = self._get_profile_text(profile).lower()
        
        # Check each predefined topic
        for topic in self.TOPICS:
            if topic.lower() in text:
                topics.append(topic)
        
        return topics
    
    def _llm_extraction(self, profile: ProspectProfile) -> List[str]:
        """LLM-based topic extraction"""
        try:
            prompt = self._build_extraction_prompt(profile)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting domain topics from professional profiles. Identify relevant topics from a predefined list."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result.get("topics", [])
            
        except Exception as e:
            print(f"Error in LLM topic extraction: {str(e)}")
            return []
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile"""
        parts = []
        if profile.headline:
            parts.append(profile.headline)
        if profile.bio:
            parts.append(profile.bio)
        if profile.company_name:
            parts.append(profile.company_name)
        for content in profile.recent_content_sample[:5]:
            parts.append(content.text)
        return " ".join(parts)
    
    def _build_extraction_prompt(self, profile: ProspectProfile) -> str:
        """Build prompt for topic extraction"""
        text = self._get_profile_text(profile)
        
        return f"""Extract relevant topics from this profile.

Profile:
{text[:1500]}

Available Topics:
{', '.join(self.TOPICS)}

Instructions:
1. Identify ALL topics that are relevant to this profile
2. Be generous - if there's any mention or connection, include it
3. Return only topics from the predefined list

Return your response as JSON with this exact key:
{{
    "topics": ["topic1", "topic2", ...]
}}"""

