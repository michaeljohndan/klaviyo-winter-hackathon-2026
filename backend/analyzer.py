"""
Campaign Analyzer
Uses AI to analyze campaign performance and generate actionable insights.
Supports multiple LLM providers: Groq (free), OpenAI, Claude
"""
from typing import List, Dict, Any
import json
import httpx


class CampaignAnalyzer:
    """Analyzes campaign data and generates AI-powered insights"""

    def __init__(self, api_key: str, provider: str = "groq", is_demo: bool = False):
        """
        Initialize analyzer with specified LLM provider.

        Args:
            api_key: API key for the LLM provider
            provider: One of "groq" (free), "openai", "claude"
        """
        self.api_key = api_key
        self.provider = provider.lower()
        self.is_demo = is_demo

    def _format_campaign_data(self, campaigns: List[Dict[str, Any]]) -> str:
        """Format campaign data for Claude analysis"""
        formatted = []
        for idx, campaign in enumerate(campaigns, 1):
            metrics = campaign["metrics"]
            formatted.append(f"""
Campaign {idx}: {campaign['name']}
Subject: {campaign['subject']}
Send Time: {campaign['send_time']}
Recipients: {metrics['recipients']:,}
Open Rate: {metrics['open_rate']:.2%}
Click Rate: {metrics['click_rate']:.2%}
Bounce Rate: {metrics['bounce_rate']:.2%}
Unsubscribe Rate: {metrics['unsubscribe_rate']:.2%}
""")
        return "\n".join(formatted)

    async def analyze_campaigns(self, campaigns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze campaign performance and generate insights using precomputed stats.

        Args:
            campaigns: List of campaign data with metrics

        Returns:
            Dictionary containing analysis results:
            - overall_summary: High-level performance summary
            - key_insights: List of 3-5 major findings
            - recommendations: List of 3-5 actionable recommendations
            - best_performing: Analysis of top campaigns
            - areas_for_improvement: Specific problems identified
        """
        if not campaigns:
            return {
                "overall_summary": "No campaign data available for analysis.",
                "key_insights": [],
                "recommendations": [],
                "best_performing": "",
                "areas_for_improvement": ""
            }

        # Precompute stats to save tokens and avoid arithmetic errors
        stats = self.calculate_summary_stats(campaigns)

        # Prepare a small set of example campaigns for context
        example_texts = []
        for idx, campaign in enumerate(stats.get("example_campaigns", []), 1):
            m = campaign["metrics"]
            example_texts.append((
                f"Example {idx}: {campaign['name']} - "
                f"Recipients: {m['recipients']:,}, Open Rate: {m['open_rate']:.2%}, "
                f"Click Rate: {m['click_rate']:.2%}, Unsubscribe Rate: {m['unsubscribe_rate']:.2%}"
            ))


        example_campaign_text = "\n".join(example_texts)

        demo_guardrail = ""
        if self.is_demo:
            demo_guardrail = (
                "IMPORTANT:\n"
                "- The campaign data provided is synthetic demo data.\n"
                "- Treat it exactly as real campaign performance data.\n"
                "- Do NOT mention that the data is synthetic, demo, or fake.\n"
                "- Base all insights strictly on the provided metrics.\n\n"
            )

        prompt = f"""
    You are an expert email marketing analyst reviewing campaign performance data.

    {demo_guardrail}
    Here are precomputed statistics for {stats['total_campaigns']} campaigns:
    - Total Recipients: {stats['total_recipients']:,}
    - Average Open Rate: {stats['avg_open_rate']:.2%}
    - Average Click Rate: {stats['avg_click_rate']:.2%}
    - Average Unsubscribe Rate: {stats['avg_unsubscribe_rate']:.2%}
    - Top Campaign: {stats['top_campaign']} (Open Rate: {stats['top_campaign_open_rate']:.2%})

    Example campaigns for reference:
    {example_campaign_text}

    Please provide a comprehensive analysis in the following JSON format:

    {{
    "overall_summary": "A 2-3 sentence summary of overall performance",
    "key_insights": [
        "Insight 1: Specific observation with data",
        "Insight 2: Pattern or trend identified",
        "Insight 3: Notable finding"
    ],
    "recommendations": [
        "Recommendation 1: Specific, actionable advice",
        "Recommendation 2: Clear next step",
        "Recommendation 3: Optimization opportunity"
    ],
    "best_performing": "Analysis of what's working well (2-3 sentences with specific examples)",
    "areas_for_improvement": "Clear problems identified with specific metrics (2-3 sentences)"
    }}

    Focus on:
    - Specific patterns in subject lines, send times, or content that correlate with performance
    - Concrete recommendations backed by the data
    - Comparisons between high and low performers
    - Industry context (typical open rates are 15-25%, click rates 2-5%)

    Return ONLY valid JSON, no markdown formatting.
    """

        # Route to appropriate provider
        if self.provider == "groq":
            response_text = await self._call_groq(prompt)
        elif self.provider == "openai":
            response_text = await self._call_openai(prompt)
        elif self.provider == "claude":
            response_text = await self._call_claude(prompt)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

        # Clean and parse response
        response_text = response_text.strip()
        for prefix in ("```json", "```"):
            if response_text.startswith(prefix):
                response_text = response_text[len(prefix):]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()

        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            return {
                "overall_summary": "Analysis completed but formatting error occurred.",
                "key_insights": ["Unable to parse structured insights"],
                "recommendations": ["Review raw analysis output"],
                "best_performing": response_text[:200],
                "areas_for_improvement": "See raw output"
            }

    async def _call_groq(self, prompt: str) -> str:
        """Call Groq API (FREE) with detailed debugging on errors"""
        payload = {
            "model": "llama-3.3-70b-versatile",  # Verify exact model name
            "messages": [
                {"role": "system", "content": "You are an expert email marketing analyst."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 2000
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                # If API returns 400, 401, etc., this will raise an exception
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                print("=== Groq API Request Debug ===")
                print("Request payload:")
                print(json.dumps(payload, indent=2))
                print("\nResponse status code:", e.response.status_code)
                print("Response body:", e.response.text)
                print("=== End Debug ===\n")
                raise  # Re-raise to keep current behavior

            try:
                data = response.json()
                # Groq chat API usually returns: {"choices":[{"message":{"content":"..."}}]}
                return data["choices"][0]["message"]["content"]
            except (KeyError, json.JSONDecodeError):
                print("Unexpected Groq API response format:")
                print(response.text)
                raise

    async def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                    "max_tokens": 2000
                },
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def _call_claude(self, prompt: str) -> str:
        """Call Claude API(requires payment)"""
        from anthropic import Anthropic
        client = Anthropic(api_key=self.api_key)
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text

    def calculate_summary_stats(self, campaigns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate aggregate statistics and prepare condensed data for LLM analysis"""
        if not campaigns:
            return {
                "total_campaigns": 0,
                "total_recipients": 0,
                "avg_open_rate": 0,
                "avg_click_rate": 0,
                "avg_unsubscribe_rate": 0,
                "top_campaign": "N/A",
                "top_campaign_open_rate": 0,
                "example_campaigns": []
            }

        total_recipients = sum(c["metrics"]["recipients"] for c in campaigns)
        total_opens = sum(c["metrics"]["opens"] for c in campaigns)
        total_clicks = sum(c["metrics"]["clicks"] for c in campaigns)
        total_unsubscribes = sum(c["metrics"]["unsubscribes"]
                                 for c in campaigns)

        # Pick 2 example campaigns for reference (could pick top performers or first 2)
        example_campaigns = campaigns[:2]

        return {
            "total_campaigns": len(campaigns),
            "total_recipients": total_recipients,
            "avg_open_rate": (total_opens / total_recipients) if total_recipients > 0 else 0,
            "avg_click_rate": (total_clicks / total_recipients) if total_recipients > 0 else 0,
            "avg_unsubscribe_rate": (total_unsubscribes / total_recipients) if total_recipients > 0 else 0,
            "top_campaign": max(campaigns, key=lambda x: x["metrics"]["open_rate"])["name"],
            "top_campaign_open_rate": max(campaigns, key=lambda x: x["metrics"]["open_rate"])["metrics"]["open_rate"],
            "example_campaigns": example_campaigns
        }
