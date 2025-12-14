"""
ContextAgent: Merges Reddit post data and web research into a comprehensive summary.
"""
import os
from openai import OpenAI
from typing import Optional
from database.models import RedditPost, ExtractedIdea, ResearchResult, ContextSummary


class ContextAgent:
    """Agent that creates comprehensive context summaries"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def create_summary(
        self,
        reddit_post: RedditPost,
        idea: ExtractedIdea,
        research: Optional[ResearchResult] = None
    ) -> ContextSummary:
        """
        Create a comprehensive summary merging Reddit and web research data.
        
        Args:
            reddit_post: Original Reddit post
            idea: Extracted idea
            research: Optional research results
        
        Returns:
            ContextSummary object
        """
        prompt = self._build_prompt(reddit_post, idea, research)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert business analyst. Create clear, concise summaries that synthesize information from multiple sources to provide comprehensive context about B2B SaaS opportunities."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.5,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            
            return ContextSummary(
                summary=result.get("summary", ""),
                key_insights=result.get("key_insights", []),
                market_context=result.get("market_context")
            )
            
        except Exception as e:
            print(f"Error in ContextAgent: {str(e)}")
            # Fallback summary
            return ContextSummary(
                summary=f"{idea.idea_description}. This idea emerged from a discussion in r/{reddit_post.subreddit}.",
                key_insights=[idea.core_value_proposition or "Value proposition to be determined"],
                market_context="Market context requires further research"
            )
    
    def _build_prompt(
        self,
        reddit_post: RedditPost,
        idea: ExtractedIdea,
        research: Optional[ResearchResult]
    ) -> str:
        """Build the context summarization prompt"""
        
        research_text = ""
        if research and research.insights:
            research_text = "\n\nWeb Research Insights:\n" + "\n".join(
                f"- {insight}" for insight in research.insights[:5]
            )
            if research.competitor_mentions:
                research_text += f"\n\nCompetitor Mentions: {research.competitor_mentions}"
        
        return f"""Create a comprehensive summary of this B2B SaaS idea by combining information from the Reddit discussion and web research.

Reddit Post Context:
- Title: {reddit_post.title}
- Content: {reddit_post.content[:1000]}
- Subreddit: r/{reddit_post.subreddit}
- Engagement: {reddit_post.score} upvotes, {reddit_post.num_comments} comments

Extracted Idea:
- Title: {idea.idea_title}
- Description: {idea.idea_description}
- Target Audience: {idea.target_audience or 'Not specified'}
- Value Proposition: {idea.core_value_proposition or 'Not specified'}
{research_text}

Instructions:
1. Create a 3-4 sentence summary that synthesizes the Reddit discussion and web research
2. Extract 3-5 key insights that support this idea
3. Provide market context based on the research findings

Return your response as JSON with these exact keys:
{{
    "summary": "string (3-4 sentences synthesizing Reddit + research)",
    "key_insights": ["insight 1", "insight 2", "insight 3"],
    "market_context": "string (1-2 sentences about market conditions)"
}}"""

