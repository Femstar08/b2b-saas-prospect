"""
Supabase client for database operations.
"""
import os
from supabase import create_client, Client
from typing import Dict, Any, List, Optional
from database.models import IdeaRecord
from database.prospect_models import ProspectProfile


class SupabaseClient:
    """Client for interacting with Supabase database"""
    
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        
        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set")
        
        self.client: Client = create_client(url, key)
        self.table_name = "ideas"
        self.prospects_table_name = "bl_crm_prospects"
        self.tags_table_name = "prospect_tags"
        self.prospects_tags_table_name = "bl_crm_prospects_tags"
        self.leads_table_name = "leads"
    
    def save_idea(self, idea_record: IdeaRecord) -> Optional[str]:
        """
        Save an idea record to Supabase.
        
        Args:
            idea_record: IdeaRecord to save
        
        Returns:
            Record ID if successful, None otherwise
        """
        try:
            data = idea_record.to_dict()
            result = self.client.table(self.table_name).insert(data).execute()
            
            if result.data:
                return result.data[0].get('id')
            return None
            
        except Exception as e:
            print(f"Error saving idea to Supabase: {str(e)}")
            return None
    
    def get_ideas(
        self,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "created_at",
        ascending: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Fetch ideas from Supabase.
        
        Args:
            limit: Maximum number of records
            offset: Offset for pagination
            order_by: Column to order by
            ascending: Sort order
        
        Returns:
            List of idea records
        """
        try:
            query = self.client.table(self.table_name).select("*")
            
            if order_by:
                query = query.order(order_by, desc=not ascending)
            
            result = query.limit(limit).offset(offset).execute()
            return result.data if result.data else []
            
        except Exception as e:
            print(f"Error fetching ideas from Supabase: {str(e)}")
            return []
    
    def get_idea_by_id(self, idea_id: str) -> Optional[Dict[str, Any]]:
        """Get a single idea by ID"""
        try:
            result = self.client.table(self.table_name).select("*").eq("id", idea_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error fetching idea {idea_id}: {str(e)}")
            return None
    
    # Prospect profile methods (using bl_crm_prospects)
    def save_prospect_profile(
        self,
        profile: ProspectProfile,
        only_new: bool = False
    ) -> Optional[str]:
        """
        Save or update a prospect profile to bl_crm_prospects with deduplication.
        
        Args:
            profile: ProspectProfile to save
            only_new: If True, only create new profiles (don't update existing)
        
        Returns:
            Record ID if successful, None otherwise
        """
        try:
            data = profile.to_dict()
            
            # Check for existing profile (deduplication by platform + profile_url)
            existing = self.client.table(self.prospects_table_name).select("id").eq(
                "pm_platform", data["pm_platform"]
            ).eq("pm_profile_url", data["pm_profile_url"]).execute()
            
            if existing.data:
                existing_id = existing.data[0]["id"]
                if only_new:
                    # Skip if only_new is True
                    return existing_id
                else:
                    # Update existing
                    result = self.client.table(self.prospects_table_name).update(
                        data
                    ).eq("id", existing_id).execute()
                    return existing_id if result.data else None
            else:
                # Create new
                result = self.client.table(self.prospects_table_name).insert(data).execute()
                return result.data[0].get("id") if result.data else None
                
        except Exception as e:
            print(f"Error saving prospect profile: {str(e)}")
            return None
    
    def get_prospect_profiles(
        self,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "overall_score",
        ascending: bool = False,
        min_overall_score: Optional[float] = None,
        platform: Optional[str] = None,
        country_filter: Optional[str] = None,
        role_tags: Optional[List[str]] = None,
        relationship_tags: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch prospect profiles from Supabase with filtering.
        
        Args:
            limit: Maximum number of records
            offset: Offset for pagination
            order_by: Column to order by
            ascending: Sort order
            min_overall_score: Minimum overall score filter
            platform: Platform filter
            country_filter: Country filter
            role_tags: Filter by role tags (any match)
            relationship_tags: Filter by relationship tags (any match)
        
        Returns:
            List of prospect records
        """
        try:
            query = self.client.table(self.prospects_table_name).select("*")
            
            # Apply filters (using pm_ prefixed columns)
            if min_overall_score is not None:
                query = query.gte("pm_overall_score", min_overall_score)
            if platform:
                query = query.eq("pm_platform", platform)
            if country_filter:
                query = query.eq("pm_country_filter", country_filter)
            if role_tags:
                # JSONB array contains any of the role tags
                for tag in role_tags:
                    query = query.contains("pm_role_tags", [tag])
            if relationship_tags:
                # JSONB array contains any of the relationship tags
                for tag in relationship_tags:
                    query = query.contains("pm_relationship_tags", [tag])
            
            # Apply sorting (map order_by to pm_ prefixed column if needed)
            if order_by:
                # Map common order_by values to pm_ prefixed columns
                pm_order_by = order_by
                if order_by == "overall_score":
                    pm_order_by = "pm_overall_score"
                elif order_by == "platform":
                    pm_order_by = "pm_platform"
                query = query.order(pm_order_by, desc=not ascending)
            
            result = query.limit(limit).offset(offset).execute()
            return result.data if result.data else []
            
        except Exception as e:
            print(f"Error fetching prospect profiles: {str(e)}")
            return []
    
    def get_prospect_by_id(self, prospect_id: str) -> Optional[Dict[str, Any]]:
        """Get a single prospect profile by ID"""
        try:
            result = self.client.table(self.prospects_table_name).select("*").eq(
                "id", prospect_id
            ).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error fetching prospect {prospect_id}: {str(e)}")
            return None
    
    def update_prospect_profile(
        self,
        prospect_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """
        Update a prospect profile (idempotent).
        
        Args:
            prospect_id: ID of prospect to update
            updates: Dictionary of fields to update
        
        Returns:
            True if successful, False otherwise
        """
        try:
            result = self.client.table(self.prospects_table_name).update(
                updates
            ).eq("id", prospect_id).execute()
            return bool(result.data)
        except Exception as e:
            print(f"Error updating prospect {prospect_id}: {str(e)}")
            return False
    
    # Tag management methods
    def get_tag_by_name(self, tag_name: str) -> Optional[Dict[str, Any]]:
        """Get a tag by name"""
        try:
            result = self.client.table(self.tags_table_name).select("*").eq(
                "name", tag_name
            ).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error fetching tag {tag_name}: {str(e)}")
            return None
    
    def get_or_create_tag(self, tag_name: str, category: Optional[str] = None, description: Optional[str] = None) -> Optional[str]:
        """Get existing tag or create new one, returns tag ID"""
        try:
            # Try to get existing tag
            existing = self.get_tag_by_name(tag_name)
            if existing:
                return existing["id"]
            
            # Create new tag
            tag_data = {
                "name": tag_name,
                "category": category,
                "description": description
            }
            result = self.client.table(self.tags_table_name).insert(tag_data).execute()
            return result.data[0].get("id") if result.data else None
        except Exception as e:
            print(f"Error getting/creating tag {tag_name}: {str(e)}")
            return None
    
    def get_prospect_tags(self, prospect_id: str) -> List[Dict[str, Any]]:
        """Get all tags for a prospect"""
        try:
            result = self.client.table(self.prospects_tags_table_name).select(
                "*, prospect_tags(*)"
            ).eq("prospect_id", prospect_id).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching tags for prospect {prospect_id}: {str(e)}")
            return []
    
    def add_prospect_tag(self, prospect_id: str, tag_name: str, category: Optional[str] = None) -> bool:
        """Add a tag to a prospect"""
        try:
            # Get or create tag
            tag_id = self.get_or_create_tag(tag_name, category)
            if not tag_id:
                return False
            
            # Check if tag already exists
            existing = self.client.table(self.prospects_tags_table_name).select("*").eq(
                "prospect_id", prospect_id
            ).eq("tag_id", tag_id).execute()
            
            if existing.data:
                return True  # Already exists
            
            # Add tag
            result = self.client.table(self.prospects_tags_table_name).insert({
                "prospect_id": prospect_id,
                "tag_id": tag_id
            }).execute()
            return bool(result.data)
        except Exception as e:
            print(f"Error adding tag {tag_name} to prospect {prospect_id}: {str(e)}")
            return False
    
    def remove_prospect_tag(self, prospect_id: str, tag_id: str) -> bool:
        """Remove a tag from a prospect"""
        try:
            result = self.client.table(self.prospects_tags_table_name).delete().eq(
                "prospect_id", prospect_id
            ).eq("tag_id", tag_id).execute()
            return True
        except Exception as e:
            print(f"Error removing tag {tag_id} from prospect {prospect_id}: {str(e)}")
            return False
    
    def add_prospect_tags(self, prospect_id: str, tag_names: List[str], category: Optional[str] = None) -> int:
        """Add multiple tags to a prospect, returns count of tags added"""
        added_count = 0
        for tag_name in tag_names:
            if self.add_prospect_tag(prospect_id, tag_name, category):
                added_count += 1
        return added_count
    
    def get_all_tags(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all tags, optionally filtered by category"""
        try:
            query = self.client.table(self.tags_table_name).select("*")
            if category:
                query = query.eq("category", category)
            result = query.execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching tags: {str(e)}")
            return []
    
    def get_prospects_by_tag(self, tag_name: str, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get prospects that have a specific tag"""
        try:
            # First get the tag ID
            tag = self.get_tag_by_name(tag_name)
            if not tag:
                return []
            
            # Get prospect IDs with this tag
            tag_result = self.client.table(self.prospects_tags_table_name).select(
                "prospect_id"
            ).eq("tag_id", tag["id"]).limit(limit).offset(offset).execute()
            
            if not tag_result.data:
                return []
            
            prospect_ids = [item["prospect_id"] for item in tag_result.data]
            
            # Get prospect details
            result = self.client.table(self.prospects_table_name).select("*").in_(
                "id", prospect_ids
            ).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching prospects by tag {tag_name}: {str(e)}")
            return []
    
    # Lead conversion methods
    def convert_prospect_to_lead(
        self,
        prospect_id: str,
        preserve_tags: bool = True,
        additional_notes: Optional[str] = None
    ) -> Optional[str]:
        """
        Convert a prospect to a lead, preserving tags.
        
        Args:
            prospect_id: ID of prospect to convert
            preserve_tags: Whether to preserve tags in lead record
            additional_notes: Additional notes to add to lead
        
        Returns:
            Lead ID if successful, None otherwise
        """
        try:
            # Get prospect data
            prospect_data = self.get_prospect_by_id(prospect_id)
            if not prospect_data:
                return None
            
            # Get prospect tags
            tags = self.get_prospect_tags(prospect_id)
            tag_names = [tag["prospect_tags"]["name"] for tag in tags if tag.get("prospect_tags")]
            
            # Map prospect to lead using LeadConverter
            from utils.lead_converter import LeadConverter
            from database.prospect_models import ProspectProfile
            
            profile = ProspectProfile.from_dict(prospect_data)
            lead_data = LeadConverter.map_prospect_to_lead(profile)
            
            # Add additional notes
            if additional_notes:
                lead_data["notes"] = (lead_data.get("notes", "") + "\n\n" + additional_notes).strip()
            
            # Preserve tags in lead data
            if preserve_tags:
                lead_data["prospect_tags"]["all_tags"] = tag_names
            
            # Create lead record
            result = self.client.table(self.leads_table_name).insert(lead_data).execute()
            lead_id = result.data[0].get("id") if result.data else None
            
            if lead_id:
                # Update prospect with conversion info
                self.client.table(self.prospects_table_name).update({
                    "converted_to_lead_id": lead_id,
                    "converted_at": "now()"
                }).eq("id", prospect_id).execute()
            
            return lead_id
        except Exception as e:
            print(f"Error converting prospect {prospect_id} to lead: {str(e)}")
            return None

