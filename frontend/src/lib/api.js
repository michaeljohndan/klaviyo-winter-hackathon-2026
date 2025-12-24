/**
 * API Client for Campaign Analyzer Backend
 */

const API_BASE_URL = 'http://localhost:8000';

export async function analyzeCampaigns(klaviyoApiKey, aiApiKey, aiProvider = 'groq', campaignLimit = 10) {
  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      klaviyo_api_key: klaviyoApiKey,
      ai_api_key: aiApiKey,
      ai_provider: aiProvider,
      campaign_limit: campaignLimit,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Analysis failed');
  }

  return response.json();
}

export async function checkHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`);
  return response.json();
}
