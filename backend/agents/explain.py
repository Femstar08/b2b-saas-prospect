"""
ExplainAgent: Provides human-readable explanations for the scores.
"""
import os
from openai import OpenAI
from database.models import ContextSummary, ScoreBreakdown


class ExplainAgent:
    """Agent that explains score rationale"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def explain_score(
        self,
        context_summary: ContextSummary,
        score_breakdown: ScoreBreakdown
    ) -> str:
        """
        Generate a human-readable explanation of the score.
        
        Args:
            context_summary: Context summary with idea information
            score_breakdown: Score breakdown across dimensions
        
        Returns:
            Explanation string (approximately 150 words)
        """
        prompt = self._build_prompt(context_summary, score_breakdown)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a business analyst explaining investment decisions. Write clear, concise explanations (approximately 150 words) that justify scores using evidence from Reddit discussions and web research."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error in ExplainAgent: {str(e)}")
            # Fallback explanation
            return self._generate_fallback_explanation(score_breakdown)
    
    def _build_prompt(
        self,
        context_summary: ContextSummary,
        score_breakdown: ScoreBreakdown
    ) -> str:
        """Build the explanation prompt"""
        total_score = score_breakdown.weighted_total
        
        return f"""Explain why this B2B SaaS idea received a total score of {total_score:.1f}/100.

Context Summary:
{context_summary.summary}

Key Insights:
{chr(10).join(f"- {insight}" for insight in context_summary.key_insights)}

Score Breakdown:
- Novelty: {score_breakdown.novelty}/100 (20% weight)
- Demand Signal: {score_breakdown.demand_signal}/100 (20% weight)
- Feasibility: {score_breakdown.feasibility}/100 (15% weight)
- Competition: {score_breakdown.competition}/100 (15% weight) - Note: Low competition = high score
- Monetisability: {score_breakdown.monetisability}/100 (15% weight)
- B2B Fit: {score_breakdown.b2b_fit}/100 (15% weight)

Weighted Total: {total_score:.1f}/100

Instructions:
Write a clear, concise explanation (approximately 150 words) that:
1. Explains the overall score and what it means
2. Highlights the strongest and weakest dimensions
3. References specific evidence from the Reddit discussion and web research
4. Provides actionable insights about the idea's potential

Be specific and evidence-based. Use the context to justify the scores."""

    def _generate_fallback_explanation(self, score_breakdown: ScoreBreakdown) -> str:
        """Generate a basic fallback explanation"""
        total = score_breakdown.weighted_total
        
        if total >= 70:
            assessment = "strong potential"
        elif total >= 50:
            assessment = "moderate potential"
        else:
            assessment = "limited potential"
        
        return f"""This idea shows {assessment} with a total score of {total:.1f}/100. The scoring considers novelty ({score_breakdown.novelty}/100), demand signals ({score_breakdown.demand_signal}/100), feasibility ({score_breakdown.feasibility}/100), competition level ({score_breakdown.competition}/100), monetization potential ({score_breakdown.monetisability}/100), and B2B market fit ({score_breakdown.b2b_fit}/100). Further research and validation would help refine these assessments."""

