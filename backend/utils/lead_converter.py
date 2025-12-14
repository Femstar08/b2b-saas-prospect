"""
Lead conversion utility for ProspectMatcherUK.
Converts prospects to leads while preserving tags.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from database.prospect_models import ProspectProfile


class LeadConverter:
    """Converts prospects to leads"""
    
    @staticmethod
    def map_prospect_to_lead(prospect: ProspectProfile) -> Dict[str, Any]:
        """
        Map prospect data to lead record structure.
        
        Args:
            prospect: ProspectProfile to convert
        
        Returns:
            Dictionary with lead fields
        """
        # Map prospect fields to lead fields
        # Adjust field names based on actual leads table structure
        lead_data = {
            # Basic information
            'name': prospect.name,
            'company_name': prospect.company_name,
            'email': None,  # May need to be extracted or left null
            'phone': None,  # May need to be extracted or left null
            'location': prospect.location,
            
            # Source information
            'source': f"ProspectMatcherUK - {prospect.platform.value}",
            'notes': f"Converted from prospect. Profile: {prospect.profile_url}\n"
                    f"Bio: {prospect.bio or 'N/A'}\n"
                    f"Overall Score: {prospect.scores.overall_score or 0:.1f}/100",
            
            # Store original prospect data for reference
            'prospect_id': prospect.id,
            'prospect_profile_url': prospect.profile_url,
            'prospect_platform': prospect.platform.value,
            
            # Store tags as JSON for preservation
            'prospect_tags': {
                'role_tags': prospect.classification.role_tags,
                'relationship_tags': prospect.classification.relationship_tags,
                'discovery_source': prospect.platform.value,
                'discovery_method': 'keyword_search',  # Default, can be updated
                'intent_signals': []
            },
            
            # Store scores for reference
            'prospect_scores': {
                'overall_score': prospect.scores.overall_score,
                'intent_score': prospect.scores.intent_score,
                'openness_score': prospect.scores.openness_score,
                'business_alignment_score': prospect.scores.business_alignment_score
            },
            
            'created_at': datetime.utcnow()
        }
        
        return lead_data
    
    @staticmethod
    def get_tags_to_preserve(prospect: ProspectProfile, tag_names: List[str]) -> List[str]:
        """
        Get list of tag names to preserve during conversion.
        
        Args:
            prospect: ProspectProfile being converted
            tag_names: List of tag names from junction table
        
        Returns:
            List of tag names to preserve
        """
        # Include all tags from the prospect
        tags_to_preserve = tag_names.copy()
        
        # Add discovery source tag
        tags_to_preserve.append(prospect.platform.value)
        
        # Add classification tags
        tags_to_preserve.extend(prospect.classification.role_tags)
        tags_to_preserve.extend(prospect.classification.relationship_tags)
        
        # Add intent signal tags if applicable
        if prospect.scores.intent_score and prospect.scores.intent_score > 80:
            tags_to_preserve.append("high_intent")
        if prospect.scores.decision_stage_score and prospect.scores.decision_stage_score == 100:
            tags_to_preserve.append("ready_to_act")
        
        # Deduplicate
        return list(set(tags_to_preserve))

