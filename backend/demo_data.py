"""
Demo Data Generator for Klaviyo Campaign Analyzer
Generates realistic campaign data for demonstration purposes
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class DemoDataGenerator:
    """Generates realistic demo campaign data"""
    
    # Realistic campaign names
    CAMPAIGN_NAMES = [
        "Holiday Sale 2024 - 40% Off Everything",
        "Welcome Series - New Customer Day 1",
        "Cart Abandonment Reminder #2",
        "Flash Sale: 24 Hours Only!",
        "Product Launch: New Collection",
        "Re-engagement: We Miss You",
        "Weekly Newsletter - Best Sellers",
        "VIP Early Access - Members Only",
        "End of Season Clearance",
        "Customer Appreciation Week",
        "Back in Stock Alert",
        "Birthday Special Offer",
        "Referral Program Reminder",
        "Post-Purchase Follow Up",
        "Seasonal Collection Preview"
    ]
    
    # Realistic subject lines
    SUBJECT_LINES = [
        "🎁 Your exclusive 40% off code inside",
        "Welcome! Here's 15% off your first order",
        "You left something behind... 🛒",
        "⚡ FLASH SALE: Ends Tonight!",
        "Introducing our newest collection ✨",
        "We noticed you've been away...",
        "This week's top picks just for you",
        "VIP Access: Shop Before Everyone Else",
        "Final hours: Up to 70% off",
        "Thank you for being amazing! 💙",
        "It's back! Your favorite item is in stock",
        "Happy Birthday! Here's a gift from us 🎂",
        "Give $20, Get $20 - Share the love",
        "How are you enjoying your purchase?",
        "Sneak peek: Coming next week!"
    ]
    
    @staticmethod
    def generate_campaigns(count: int = 10) -> List[Dict[str, Any]]:
        """Generate demo campaign data"""
        campaigns = []
        
        # Use different indices to pair names with subjects
        indices = random.sample(range(len(DemoDataGenerator.CAMPAIGN_NAMES)), min(count, len(DemoDataGenerator.CAMPAIGN_NAMES)))
        
        for i, idx in enumerate(indices):
            # Generate realistic metrics
            recipients = random.randint(5000, 50000)
            
            # Open rates typically 15-30%
            open_rate = random.uniform(0.12, 0.35)
            opens = int(recipients * open_rate)
            
            # Click rates typically 2-8% of recipients (not opens)
            click_rate = random.uniform(0.015, 0.08)
            clicks = int(recipients * click_rate)
            
            # Bounce rates typically 1-5%
            bounce_rate = random.uniform(0.005, 0.05)
            bounces = int(recipients * bounce_rate)
            
            # Unsubscribe rates typically 0.1-0.5%
            unsubscribe_rate = random.uniform(0.001, 0.005)
            unsubscribes = int(recipients * unsubscribe_rate)
            
            # Generate send time (last 30 days)
            days_ago = random.randint(1, 30)
            send_time = (datetime.now() - timedelta(days=days_ago)).isoformat()
            
            campaign = {
                "id": f"demo_{i+1}",
                "name": DemoDataGenerator.CAMPAIGN_NAMES[idx],
                "subject": DemoDataGenerator.SUBJECT_LINES[idx],
                "send_time": send_time,
                "status": "Sent",
                "metrics": {
                    "recipients": recipients,
                    "opens": opens,
                    "clicks": clicks,
                    "bounces": bounces,
                    "unsubscribes": unsubscribes,
                    "open_rate": open_rate,
                    "click_rate": click_rate,
                    "bounce_rate": bounce_rate,
                    "unsubscribe_rate": unsubscribe_rate
                }
            }
            
            campaigns.append(campaign)
        
        # Sort by send_time (most recent first)
        campaigns.sort(key=lambda x: x["send_time"], reverse=True)
        
        return campaigns
    
    @staticmethod
    async def generate_demo_response(count: int = 10) -> Dict[str, Any]:
        """
        Generate complete demo response using REAL AI analysis
        on dummy campaign data.
        """
        from analyzer import CampaignAnalyzer

        campaigns = DemoDataGenerator.generate_campaigns(count)

        analyzer = CampaignAnalyzer(
            api_key=GROQ_API_KEY,
            provider="groq",
            is_demo=True  # NEW FLAG
        )

        summary_stats = analyzer.calculate_summary_stats(campaigns)

        analysis = await analyzer.analyze_campaigns(campaigns) 

        return {
            "campaigns": campaigns,
            "analysis": analysis,
            "summary_stats": summary_stats
        }


# Quick test function
if __name__ == "__main__":
    import json
    
    print("Generating demo campaign data...")
    demo_response = asyncio.run(DemoDataGenerator.generate_demo_response(10))
    
    print(f"\n✅ Generated {len(demo_response['campaigns'])} campaigns")
    print(f"📊 Total recipients: {demo_response['summary_stats']['total_recipients']:,}")
    print(f"📈 Avg open rate: {demo_response['summary_stats']['avg_open_rate']:.2%}")
    print(f"🖱️  Avg click rate: {demo_response['summary_stats']['avg_click_rate']:.2%}")
    
    print("\n📋 Sample campaign:")
    print(json.dumps(demo_response['campaigns'][0], indent=2))
    
    print("\n💡 Sample insight:")
    print(demo_response['analysis']['key_insights'][0])
