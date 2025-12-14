"""
Apify client for Actor execution and dataset retrieval.
"""
import os
from typing import List, Dict, Any, Optional
import httpx
from database.prospect_models import ProspectProfile, Platform


class ApifyClient:
    """Client for interacting with Apify platform"""
    
    def __init__(self):
        self.api_token = os.getenv("APIFY_API_TOKEN")
        self.base_url = "https://api.apify.com/v2"
    
    def run_actor(
        self,
        actor_id: str,
        input_data: Dict[str, Any],
        wait_for_finish: bool = False
    ) -> Dict[str, Any]:
        """
        Run an Apify Actor.
        
        Args:
            actor_id: Apify Actor ID
            input_data: Input data for the Actor
            wait_for_finish: Whether to wait for Actor to finish
        
        Returns:
            Run information dictionary
        """
        if not self.api_token:
            raise ValueError("APIFY_API_TOKEN not set")
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            
            # Start Actor run
            response = httpx.post(
                f"{self.base_url}/acts/{actor_id}/runs",
                headers=headers,
                json={"input": input_data},
                timeout=30.0
            )
            
            if response.status_code == 201:
                run_data = response.json()["data"]
                run_id = run_data["id"]
                
                if wait_for_finish:
                    # Poll for completion
                    return self._wait_for_run_completion(actor_id, run_id)
                
                return run_data
            else:
                raise Exception(f"Apify API error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"Error running Apify Actor {actor_id}: {str(e)}")
            raise
    
    def _wait_for_run_completion(self, actor_id: str, run_id: str, timeout: int = 300) -> Dict[str, Any]:
        """Wait for Actor run to complete"""
        import time
        
        headers = {
            "Authorization": f"Bearer {self.api_token}"
        }
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            response = httpx.get(
                f"{self.base_url}/acts/{actor_id}/runs/{run_id}",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                run_data = response.json()["data"]
                status = run_data.get("status")
                
                if status == "SUCCEEDED":
                    return run_data
                elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                    raise Exception(f"Actor run {run_id} {status}")
                
                # Still running, wait and retry
                time.sleep(5)
            else:
                raise Exception(f"Error checking run status: {response.status_code}")
        
        raise Exception(f"Actor run {run_id} timed out after {timeout} seconds")
    
    def get_dataset_items(self, dataset_id: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Get items from an Apify dataset.
        
        Args:
            dataset_id: Apify dataset ID
            limit: Maximum number of items to retrieve
        
        Returns:
            List of dataset items
        """
        if not self.api_token:
            raise ValueError("APIFY_API_TOKEN not set")
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}"
            }
            
            params = {
                "limit": limit,
                "format": "json"
            }
            
            response = httpx.get(
                f"{self.base_url}/datasets/{dataset_id}/items",
                headers=headers,
                params=params,
                timeout=30.0
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise Exception(f"Apify API error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"Error getting dataset items: {str(e)}")
            raise
    
    def normalize_apify_profile(
        self,
        apify_item: Dict[str, Any],
        platform: Platform
    ) -> Optional[ProspectProfile]:
        """
        Normalize Apify Actor result into ProspectProfile.
        
        Args:
            apify_item: Item from Apify dataset
            platform: Platform enum
        
        Returns:
            ProspectProfile or None
        """
        try:
            # Map Apify fields to ProspectProfile
            # This will vary based on the specific Actor used
            profile = ProspectProfile(
                name=apify_item.get("name") or apify_item.get("fullName"),
                username=apify_item.get("username") or apify_item.get("handle"),
                profile_url=apify_item.get("url") or apify_item.get("profileUrl"),
                platform=platform,
                location=apify_item.get("location"),
                headline=apify_item.get("headline") or apify_item.get("title"),
                bio=apify_item.get("bio") or apify_item.get("description") or apify_item.get("about"),
                company_name=apify_item.get("company") or apify_item.get("companyName"),
                followers_count=apify_item.get("followersCount") or apify_item.get("followers", 0),
                data_source_run_id=apify_item.get("runId")
            )
            
            return profile
            
        except Exception as e:
            print(f"Error normalizing Apify profile: {str(e)}")
            return None

