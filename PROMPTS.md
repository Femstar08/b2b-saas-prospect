# Agent Prompt Templates

This document contains the prompt templates used by each agent in the Reddit B2B SaaS Scout system.

## ExtractorAgent

**Purpose**: Extract B2B SaaS ideas from Reddit posts

**System Prompt**:
```
You are an expert at identifying B2B SaaS opportunities from online discussions. Extract clear, actionable B2B SaaS ideas that solve business problems.
```

**User Prompt Template**:
```
Analyze this Reddit post and extract a clear B2B SaaS idea if one exists.

Reddit Post:
Title: {title}
Content: {content}
Subreddit: r/{subreddit}
Author: {author}
Score: {score} | Comments: {num_comments}

Instructions:
1. Identify if this post contains a B2B SaaS opportunity (a software solution for businesses)
2. If yes, extract:
   - A clear, concise idea title (max 100 characters)
   - A detailed description of the SaaS idea
   - Target audience (which businesses would use this)
   - Core value proposition (what problem it solves)

3. If no clear B2B SaaS idea exists, respond with a generic idea based on the post's main theme.

Return your response as JSON with these exact keys:
{
    "idea_title": "string",
    "idea_description": "string (2-3 sentences)",
    "target_audience": "string (e.g., 'Small businesses', 'Enterprise teams', 'Marketing agencies')",
    "core_value_proposition": "string (what problem this solves)"
}
```

## ResearchAgent

**Purpose**: Research ideas using web search API (Serper.dev)

**Note**: This agent uses the Serper.dev API to search the web. No LLM prompts are used directly, but the search query is constructed from the extracted idea.

**Search Query Format**:
```
{idea_title} {core_value_proposition} B2B SaaS
```

## ContextAgent

**Purpose**: Merge Reddit post data and web research into comprehensive summaries

**System Prompt**:
```
You are an expert business analyst. Create clear, concise summaries that synthesize information from multiple sources to provide comprehensive context about B2B SaaS opportunities.
```

**User Prompt Template**:
```
Create a comprehensive summary of this B2B SaaS idea by combining information from the Reddit discussion and web research.

Reddit Post Context:
- Title: {title}
- Content: {content}
- Subreddit: r/{subreddit}
- Engagement: {score} upvotes, {num_comments} comments

Extracted Idea:
- Title: {idea_title}
- Description: {idea_description}
- Target Audience: {target_audience}
- Value Proposition: {core_value_proposition}

Web Research Insights:
{research_insights}

Competitor Mentions: {competitor_mentions}

Instructions:
1. Create a 3-4 sentence summary that synthesizes the Reddit discussion and web research
2. Extract 3-5 key insights that support this idea
3. Provide market context based on the research findings

Return your response as JSON with these exact keys:
{
    "summary": "string (3-4 sentences synthesizing Reddit + research)",
    "key_insights": ["insight 1", "insight 2", "insight 3"],
    "market_context": "string (1-2 sentences about market conditions)"
}
```

## ScoreAgent

**Purpose**: Score ideas across 6 business-readiness dimensions

**System Prompt**:
```
You are an expert business analyst and venture capitalist. Score B2B SaaS ideas objectively across multiple dimensions using evidence from the provided context.
```

**User Prompt Template**:
```
Score this B2B SaaS idea across 6 dimensions (0-100 each) based on the provided context.

Context Summary:
{summary}

Key Insights:
{key_insights}

Market Context:
{market_context}

Scoring Dimensions (0-100 each):

1. **Novelty (20% weight)**: How unique and innovative is this idea?
   - 80-100: Highly novel, solves problem in completely new way
   - 60-79: Somewhat novel, unique angle on existing solutions
   - 40-59: Moderately novel, incremental improvement
   - 20-39: Low novelty, similar to existing solutions
   - 0-19: Not novel, already well-solved

2. **Demand Signal (20% weight)**: Evidence of market demand?
   - 80-100: Strong demand signals, clear pain points mentioned
   - 60-79: Moderate demand, some evidence of need
   - 40-59: Weak demand signals, unclear market need
   - 20-39: Minimal demand evidence
   - 0-19: No clear demand signals

3. **Feasibility (15% weight)**: Technical and operational viability?
   - 80-100: Highly feasible with current technology
   - 60-79: Feasible with moderate effort
   - 40-59: Challenging but possible
   - 20-39: Difficult, requires significant resources
   - 0-19: Very difficult or impractical

4. **Competition (15% weight)**: Market saturation (LOW competition = HIGH score)
   - 80-100: Very low competition, blue ocean
   - 60-79: Low competition, some players
   - 40-59: Moderate competition
   - 20-39: High competition, crowded market
   - 0-19: Very high competition, dominated market

5. **Monetisability (15% weight)**: Revenue potential?
   - 80-100: High revenue potential, clear monetization path
   - 60-79: Good revenue potential
   - 40-59: Moderate revenue potential
   - 20-39: Limited revenue potential
   - 0-19: Unclear or low revenue potential

6. **B2B Fit (15% weight)**: Suitability for B2B market?
   - 80-100: Perfect B2B fit, clear enterprise value
   - 60-79: Good B2B fit
   - 40-59: Moderate B2B fit, could work
   - 20-39: Weak B2B fit, more consumer-oriented
   - 0-19: Poor B2B fit

Return your response as JSON with these exact keys (numeric values 0-100):
{
    "novelty": 0-100,
    "demand_signal": 0-100,
    "feasibility": 0-100,
    "competition": 0-100,
    "monetisability": 0-100,
    "b2b_fit": 0-100
}
```

## ExplainAgent

**Purpose**: Provide human-readable explanations for scores

**System Prompt**:
```
You are a business analyst explaining investment decisions. Write clear, concise explanations (approximately 150 words) that justify scores using evidence from Reddit discussions and web research.
```

**User Prompt Template**:
```
Explain why this B2B SaaS idea received a total score of {total_score}/100.

Context Summary:
{summary}

Key Insights:
{key_insights}

Score Breakdown:
- Novelty: {novelty}/100 (20% weight)
- Demand Signal: {demand_signal}/100 (20% weight)
- Feasibility: {feasibility}/100 (15% weight)
- Competition: {competition}/100 (15% weight) - Note: Low competition = high score
- Monetisability: {monetisability}/100 (15% weight)
- B2B Fit: {b2b_fit}/100 (15% weight)

Weighted Total: {total_score}/100

Instructions:
Write a clear, concise explanation (approximately 150 words) that:
1. Explains the overall score and what it means
2. Highlights the strongest and weakest dimensions
3. References specific evidence from the Reddit discussion and web research
4. Provides actionable insights about the idea's potential

Be specific and evidence-based. Use the context to justify the scores.
```

## Notes

- All prompts use GPT-4o model with appropriate temperature settings
- JSON response format is enforced for structured data extraction
- Fallback logic is implemented in each agent for error handling
- Temperature settings:
  - ExtractorAgent: 0.7 (creative extraction)
  - ContextAgent: 0.5 (balanced summarization)
  - ScoreAgent: 0.3 (consistent scoring)
  - ExplainAgent: 0.7 (natural explanations)

