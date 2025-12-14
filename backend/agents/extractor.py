"""
ExtractorAgent: Extracts B2B SaaS ideas from Reddit posts using LLM.
"""
import os
from openai import OpenAI
from typing import Optional
from database.models import RedditPost, ExtractedIdea


class ExtractorAgent:
    """Agent that extracts B2B SaaS ideas from Reddit content"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def extract_idea(self, reddit_post: RedditPost) -> ExtractedIdea:
        """
        Extract a B2B SaaS idea from a Reddit post.
        
        Args:
            reddit_post: RedditPost object containing post data
        
        Returns:
            ExtractedIdea object
        """
        prompt = self._build_prompt(reddit_post)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at identifying B2B SaaS opportunities from online discussions. Extract clear, actionable B2B SaaS ideas that solve business problems."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            
            return ExtractedIdea(
                idea_title=result.get("idea_title", "Unnamed Idea"),
                idea_description=result.get("idea_description", ""),
                target_audience=result.get("target_audience"),
                core_value_proposition=result.get("core_value_proposition")
            )
            
        except Exception as e:
            print(f"Error in ExtractorAgent: {str(e)}")
            # Fallback: create a basic idea from the post title
            return ExtractedIdea(
                idea_title=reddit_post.title[:100],
                idea_description=reddit_post.content[:500] if reddit_post.content else "No description available",
                target_audience="Businesses",
                core_value_proposition="To be determined"
            )
    
    def _build_prompt(self, reddit_post: RedditPost) -> str:
        """Build the extraction prompt"""
        return f"""Analyze this Reddit post and extract a clear B2B SaaS idea if one exists.

Reddit Post:
Title: {reddit_post.title}
Content: {reddit_post.content}
Subreddit: r/{reddit_post.subreddit}
Author: {reddit_post.author}
Score: {reddit_post.score} | Comments: {reddit_post.num_comments}

Instructions:
1. Identify if this post contains a B2B SaaS opportunity (a software solution for businesses)
2. If yes, extract:
   - A clear, concise idea title (max 100 characters)
   - A detailed description of the SaaS idea
   - Target audience (which businesses would use this)
   - Core value proposition (what problem it solves)

3. If no clear B2B SaaS idea exists, respond with a generic idea based on the post's main theme.

Return your response as JSON with these exact keys:
{{
    "idea_title": "string",
    "idea_description": "string (2-3 sentences)",
    "target_audience": "string (e.g., 'Small businesses', 'Enterprise teams', 'Marketing agencies')",
    "core_value_proposition": "string (what problem this solves)"
}}"""

