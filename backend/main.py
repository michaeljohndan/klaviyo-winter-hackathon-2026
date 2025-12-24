"""
Campaign Analyzer API
FastAPI backend that connects Klaviyo data with AI analysis.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv
import httpx

from klaviyo_client import KlaviyoClient
from analyzer import CampaignAnalyzer
from demo_data import DemoDataGenerator

# Load environment variables
load_dotenv()

app = FastAPI(title="Klaviyo Campaign Analyzer")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients (will be set when API keys are provided)
klaviyo_client: Optional[KlaviyoClient] = None
analyzer: Optional[CampaignAnalyzer] = None


class AnalyzeRequest(BaseModel):
    """Request model for campaign analysis"""
    klaviyo_api_key: str
    ai_api_key: str  # Works for Groq, OpenAI, or Claude
    ai_provider: str = "groq"  # Options: "groq" (free), "openai", "claude"
    campaign_limit: int = 10
    use_demo_data: bool = False  # NEW: Allow demo data mode


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Klaviyo Campaign Analyzer API",
        "version": "1.0.0"
    }


@app.get("/api/demo")
async def get_demo_data():
    """
    Get demo campaign data for testing/presentation purposes.
    No API keys required!
    """
    return await DemoDataGenerator.generate_demo_response(10)


@app.post("/api/analyze")
async def analyze_campaigns(request: AnalyzeRequest):
    """
    Main endpoint: Fetch campaigns from Klaviyo and analyze with AI.
    
    Request body:
    - klaviyo_api_key: Your Klaviyo private API key (not needed if use_demo_data=true)
    - ai_api_key: API key for AI provider (not needed if use_demo_data=true)
    - ai_provider: Which AI to use - "groq" (FREE), "openai", or "claude"
    - campaign_limit: Number of campaigns to analyze (default 10)
    - use_demo_data: Set to true to use demo data (for presentations/testing)
    
    Returns:
    - campaigns: Raw campaign data with metrics
    - analysis: AI-generated insights and recommendations
    - summary_stats: Aggregate statistics
    """
    # Demo mode - no API keys required!
    if request.use_demo_data:
        print("Using demo data mode...")
        return DemoDataGenerator.generate_demo_response(request.campaign_limit)
    
    try:
        # Initialize clients with provided keys
        klaviyo = KlaviyoClient(request.klaviyo_api_key)
        ai_analyzer = CampaignAnalyzer(request.ai_api_key, request.ai_provider)
        
        # Fetch campaigns with metrics
        print(f"Fetching {request.campaign_limit} campaigns from Klaviyo...")
        campaigns = await klaviyo.get_campaigns_with_metrics(request.campaign_limit)
        
        if not campaigns:
            return {
                "campaigns": [],
                "analysis": {
                    "overall_summary": "No sent campaigns found in your Klaviyo account.",
                    "key_insights": ["No data available for analysis"],
                    "recommendations": ["Create and send some campaigns to get started"],
                    "best_performing": "N/A",
                    "areas_for_improvement": "N/A"
                },
                "summary_stats": ai_analyzer.calculate_summary_stats([])
            }
        
        print(f"Found {len(campaigns)} campaigns. Analyzing with {request.ai_provider.upper()}...")
        
        # Generate AI analysis
        analysis = await ai_analyzer.analyze_campaigns(campaigns)
        
        # Calculate summary statistics
        summary_stats = ai_analyzer.calculate_summary_stats(campaigns)
        
        print("Analysis complete!")
        
        return {
            "campaigns": campaigns,
            "analysis": analysis,
            "summary_stats": summary_stats
        }
    
    except ValueError as e:
        # Catch validation errors from KlaviyoClient or API
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            raise HTTPException(
                status_code=401,
                detail="Invalid API key. Please check your credentials."
            )
        elif e.response.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please try again in a moment."
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"API error: {str(e)}"
            )
    except Exception as e:
        print(f"Error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@app.get("/api/health")
async def health_check():
    """Detailed health check"""
    return {
        "api": "online",
        "klaviyo_configured": klaviyo_client is not None,
        "analyzer_configured": analyzer is not None
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
