"""
ScoreAgent: Scores ideas across 6 business-readiness dimensions.
"""
import os
from openai import OpenAI
from database.models import ContextSummary, ScoreBreakdown


class ScoreAgent:
    """Agent that scores ideas across 6 dimensions"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
        
        # Dimension weights
        self.weights = {
            'novelty': 0.20,
            'demand_signal': 0.20,
            'feasibility': 0.15,
            'competition': 0.15,
            'monetisability': 0.15,
            'b2b_fit': 0.15
        }
    
    def score_idea(self, context_summary: ContextSummary) -> ScoreBreakdown:
        """
        Score an idea across 6 dimensions.
        
        Args:
            context_summary: ContextSummary with idea information
        
        Returns:
            ScoreBreakdown with scores for each dimension
        """
        prompt = self._build_prompt(context_summary)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert business analyst and venture capitalist. Score B2B SaaS ideas objectively across multiple dimensions using evidence from the provided context."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Lower temperature for more consistent scoring
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            
            return ScoreBreakdown(
                novelty=float(result.get("novelty", 50)),
                demand_signal=float(result.get("demand_signal", 50)),
                feasibility=float(result.get("feasibility", 50)),
                competition=float(result.get("competition", 50)),
                monetisability=float(result.get("monetisability", 50)),
                b2b_fit=float(result.get("b2b_fit", 50))
            )
            
        except Exception as e:
            print(f"Error in ScoreAgent: {str(e)}")
            # Fallback: return neutral scores
            return ScoreBreakdown(
                novelty=50.0,
                demand_signal=50.0,
                feasibility=50.0,
                competition=50.0,
                monetisability=50.0,
                b2b_fit=50.0
            )
    
    def _build_prompt(self, context_summary: ContextSummary) -> str:
        """Build the scoring prompt"""
        return f"""Score this B2B SaaS idea across 6 dimensions (0-100 each) based on the provided context.

Context Summary:
{context_summary.summary}

Key Insights:
{chr(10).join(f"- {insight}" for insight in context_summary.key_insights)}

Market Context:
{context_summary.market_context or "Not provided"}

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
{{
    "novelty": 0-100,
    "demand_signal": 0-100,
    "feasibility": 0-100,
    "competition": 0-100,
    "monetisability": 0-100,
    "b2b_fit": 0-100
}}"""

