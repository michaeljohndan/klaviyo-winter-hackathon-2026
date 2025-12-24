"""
Klaviyo API Client
Handles all interactions with Klaviyo's API for fetching campaign data.
"""
import httpx
from typing import List, Dict, Any, Optional
import asyncio


class KlaviyoClient:
    """Client for interacting with Klaviyo API"""
    
    BASE_URL = "https://a.klaviyo.com/api"
    
    def __init__(self, api_key: str):
        # Validate API key format
        if not api_key or len(api_key) < 10:
            raise ValueError("Invalid Klaviyo API key format")
        
        if not api_key.startswith("pk_"):
            raise ValueError(
                "Invalid Klaviyo API key. Must be a PRIVATE key starting with 'pk_'. "
                "Public keys (starting with 'pk_public') won't work for this app."
            )
        
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Klaviyo-API-Key {api_key}",
            "revision": "2024-07-15",  # Using stable revision
            "Accept": "application/json"
        }
    
    async def get_campaigns(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Fetch recent campaigns with their basic information.
        
        Args:
            limit: Number of campaigns to fetch (we'll slice after receiving)
            
        Returns:
            List of campaign objects with metadata
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # Klaviyo requires a channel filter - we filter for email campaigns
                # Using string formatting to avoid httpx encoding issues
                response = await client.get(
                    f"{self.BASE_URL}/campaigns/?filter=equals(messages.channel,'email')",
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                campaigns = data.get("data", [])
                
                # Sort by send_time (most recent first) and slice to limit
                campaigns.sort(
                    key=lambda x: x.get("attributes", {}).get("send_time") or "",
                    reverse=True
                )
                return campaigns[:limit]
            except httpx.HTTPStatusError as e:
                error_detail = e.response.text
                if e.response.status_code == 401:
                    raise ValueError(
                        "Invalid Klaviyo API key. Please check:\n"
                        "1. Key starts with 'pk_' (not 'pk_public')\n"
                        "2. Key was copied correctly (no extra spaces)\n"
                        "3. Key has 'Read' permissions for Campaigns"
                    )
                elif e.response.status_code == 403:
                    raise ValueError(
                        "Klaviyo API key doesn't have permission. Please:\n"
                        "1. Go to Klaviyo Settings → API Keys\n"
                        "2. Make sure your key has 'Read: Campaigns' permission\n"
                        "3. Create a new Private API key if needed"
                    )
                elif e.response.status_code == 400:
                    raise ValueError(
                        f"Bad request to Klaviyo API. This usually means:\n"
                        "1. Your API key format is incorrect\n"
                        "2. Your account doesn't have access to campaigns\n"
                        "Error details: {error_detail}"
                    )
                else:
                    raise ValueError(f"Klaviyo API error ({e.response.status_code}): {error_detail}")
            except httpx.RequestError as e:
                raise ValueError(f"Network error connecting to Klaviyo: {str(e)}")
    
    async def get_campaign_metrics(self, campaign_id: str) -> Dict[str, Any]:
        """
        Fetch detailed metrics for a specific campaign.
        
        Args:
            campaign_id: The Klaviyo campaign ID
            
        Returns:
            Dictionary containing campaign performance metrics
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # Get campaign messages - fetch all and filter client-side to avoid encoding issues
                messages_response = await client.get(
                    f"{self.BASE_URL}/campaign-messages/",
                    headers=self.headers
                )
                messages_response.raise_for_status()
                all_messages = messages_response.json().get("data", [])
                
                # Filter for this campaign client-side
                messages = [
                    msg for msg in all_messages 
                    if msg.get("relationships", {}).get("campaign", {}).get("data", {}).get("id") == campaign_id
                ]
                
                if not messages:
                    return {}
                
                # Get message stats
                message_id = messages[0]["id"]
                stats_response = await client.get(
                    f"{self.BASE_URL}/campaign-message-aggregate-reports/{message_id}/",
                    headers=self.headers
                )
                
                if stats_response.status_code == 200:
                    stats = stats_response.json().get("data", {}).get("attributes", {})
                    return stats
                
                return {}
            except Exception as e:
                print(f"Error fetching metrics for campaign {campaign_id}: {e}")
                return {}
    
    async def get_campaigns_with_metrics(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch campaigns and their associated metrics.
        This is the main method used by the analyzer.
        
        Args:
            limit: Number of campaigns to analyze
            
        Returns:
            List of campaigns with embedded metrics
        """
        campaigns = await self.get_campaigns(limit)
        
        # Filter only sent campaigns
        sent_campaigns = [
            c for c in campaigns 
            if c.get("attributes", {}).get("status") == "Sent"
        ][:limit]
        
        # Fetch metrics for each campaign concurrently
        campaign_data = []
        for campaign in sent_campaigns:
            campaign_id = campaign["id"]
            attributes = campaign["attributes"]
            
            # Get metrics
            metrics = await self.get_campaign_metrics(campaign_id)
            
            # Combine campaign info with metrics
            campaign_info = {
                "id": campaign_id,
                "name": attributes.get("name", "Untitled Campaign"),
                "subject": attributes.get("audiences", {}).get("included", [{}])[0].get("subject", "No subject"),
                "send_time": attributes.get("send_time"),
                "status": attributes.get("status"),
                "metrics": {
                    "recipients": metrics.get("unique_recipients", 0),
                    "opens": metrics.get("unique_opens", 0),
                    "clicks": metrics.get("unique_clicks", 0),
                    "bounces": metrics.get("bounces", 0),
                    "unsubscribes": metrics.get("unsubscribes", 0),
                    "open_rate": metrics.get("open_rate", 0),
                    "click_rate": metrics.get("click_rate", 0),
                    "bounce_rate": metrics.get("bounce_rate", 0),
                    "unsubscribe_rate": metrics.get("unsubscribe_rate", 0)
                }
            }
            campaign_data.append(campaign_info)
        
        return campaign_data
