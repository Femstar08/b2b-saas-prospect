"""
Relationship classification agent for ProspectMatcherUK.
Classifies profiles into relationship tags: competitor, collaborator, investor, etc.
"""
import os
from openai import OpenAI
from typing import List, Optional
from database.prospect_models import ProspectProfile, RelationshipTag


class RelationshipClassifier:
    """Agent that classifies profiles by relationship potential"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def classify_relationships(
        self,
        profile: ProspectProfile,
        user_icp: Optional[str] = None,
        user_domains: Optional[List[str]] = None
    ) -> List[str]:
        """
        Classify profile into relationship tags.
        
        Args:
            profile: ProspectProfile to classify
            user_icp: User's ideal customer profile (optional)
            user_domains: User's business domains (optional)
        
        Returns:
            List of relationship tag strings
        """
        try:
            prompt = self._build_classification_prompt(profile, user_icp, user_domains)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at identifying strategic relationship potential. Analyze profiles to determine how they relate to a business opportunity."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.4,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result.get("relationship_tags", [])
            
        except Exception as e:
            print(f"Error in relationship classification: {str(e)}")
            return []
    
    def _build_classification_prompt(
        self,
        profile: ProspectProfile,
        user_icp: Optional[str],
        user_domains: Optional[List[str]]
    ) -> str:
        """Build prompt for relationship classification"""
        text = self._get_profile_text(profile)
        role_tags = profile.classification.role_tags
        
        user_context = ""
        if user_icp:
            user_context += f"\nUser ICP: {user_icp}"
        if user_domains:
            user_context += f"\nUser Domains: {', '.join(user_domains)}"
        
        return f"""Analyze this profile and determine relationship potential.

Profile Information:
- Name: {profile.name or 'Unknown'}
- Headline: {profile.headline or 'N/A'}
- Bio: {profile.bio or 'N/A'}
- Company: {profile.company_name or 'N/A'}
- Role Tags: {', '.join(role_tags) if role_tags else 'None'}
- Followers: {profile.followers_count}
{user_context}

Profile Text:
{text[:1500]}

Available Relationship Tags:
- competitor_candidate: Very similar service mix and overlapping ICP
- collaborator_candidate: Overlapping domain but complementary skills
- helper_expert: Senior/experienced, content suggests mentoring, teaching, sharing playbooks
- ally_candidate: Uses partnership-oriented language ("partner with", "collab", "joint venture", "co-create", "open to partnerships")
- investor_candidate: Tagged as investor AND mentions "seed", "pre-seed", "angel", or investment focus matching user domains
- investee_candidate: Founder of early-stage company or solo builder, relevant focus, <10 employees or "pre-seed/bootstrapped" status
- mentor_candidate: Senior role, long experience, publishes advice content
- mentee_candidate: Junior or mid-level but highly active with ambitious language

Instructions:
1. Analyze service overlap, complementary skills, seniority, and partnership language
2. Consider the role tags already assigned
3. Assign ALL applicable relationship tags
4. Be specific - look for clear indicators

Return your response as JSON with this exact key:
{{
    "relationship_tags": ["tag1", "tag2", ...]
}}"""
    
    def _get_profile_text(self, profile: ProspectProfile) -> str:
        """Extract all text from profile for analysis"""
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

