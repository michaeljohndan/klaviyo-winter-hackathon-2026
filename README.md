# Campaign Analyzer

> AI-Powered Email Campaign Performance Analysis Tool  
> Built for Klaviyo Winter 2026 Hackathon

![Hackathon Project](https://img.shields.io/badge/Hackathon-Winter2026-blue) ![Python](https://img.shields.io/badge/Python-3.11-blue) ![React](https://img.shields.io/badge/React-18-blue)

---

## 📋 Overview

**Campaign Analyzer** is an intelligent dashboard that analyzes Klaviyo email campaigns and generates actionable insights using AI. The tool fetches campaign performance data, processes it through large language models (LLMs), and presents comprehensive visualizations with concrete recommendations.

### Key Features

- 🤖 **AI-Driven Analysis** - Powered by Groq
- 📊 **Performance Metrics** - Open rates, click rates, engagement statistics
- 💡 **Actionable Insights** - Data-backed recommendations for improvement
- 🎭 **Demo Mode** - Test without API keys using realistic synthetic data
- 📈 **Visual Dashboards** - Charts and tables for campaign comparison
- ⚡ **Fast & Free** - Uses Groq's free API for instant analysis

[Link to Demo](https://youtu.be/K4VxLj2Dllg)

### What You Get

The analyzer provides:

- **Executive Summary** - 2-3 sentence performance overview
- **Key Insights** - 3-5 major findings from your data
- **Recommendations** - 3-5 actionable suggestions to improve performance
- **Best Performing Analysis** - What's working well and why
- **Areas for Improvement** - Specific problems with metrics

---

### System Components

#### 1. Frontend (React 18)

- **Form Interface** - Klaviyo API key, AI key input, campaign count
- **Groq-Only Dropdown** - Frontend restricted to Groq for hackathon simplicity
- **CampaignDashboard** - Visualizes results with Chart.js and react-chartjs-2
- **Demo Mode Button** - Instant testing with preset API Keys and dummy campaign data

#### 2. Backend (Python 3.11 + FastAPI)

- **API Endpoints:**
  - `/` - Root health check
  - `/api/analyze` - Processes real campaign data
  - `/api/demo` - Returns synthetic demo data
  - `/api/health` - Secondary health check endpoint
- **Async Operations** - Non-blocking API calls using httpx
- **Multi-Provider Support** - Backend supports Groq, OpenAI, and Claude
- **Error Handling** - Detailed error messages for debugging

#### 3. CampaignAnalyzer

- **Statistics Calculator** - Computes aggregate metrics
- **Prompt Formatter** - Prepares data for LLM consumption
- **Provider Router** - Implements `_call_groq()`, `_call_openai()`, `_call_claude()`
- **JSON Parser** - Robust parsing with fallbacks

#### 4. DemoDataGenerator

- **Realistic Campaigns** - 15 pre-written campaign templates
- **Statistical Accuracy** - Industry-standard metric ranges
- **Pre-written Insights** - Consistent AI-like analysis
- **Guardrails** - Prevents AI from revealing demo nature

---

### Key Design Decisions

| Decision                             | Reasoning                                                                                             |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| **Frontend restricted to Groq only** | Simplify hackathon demo, avoid API costs, ensure free access. Backend remains multi-provider capable. |
| **Async httpx for API calls**        | Supports concurrent requests, non-blocking, scalable                                                  |
| **Structured JSON from AI**          | Consistent frontend rendering, easier error handling                                                  |
| **Precomputed statistics**           | Reduces token usage, avoids LLM arithmetic errors                                                     |
| **Demo mode with guardrails**        | Ensures AI treats synthetic data as real campaigns                                                    |
| **Client-side processing**           | Fetch all data, sort/filter locally (avoids API encoding issues)                                      |
| **No database**                      | Simpler setup, easier demo, stateless operation                                                       |
| **Channel filter required**          | Klaviyo API requirement - filter for email campaigns only                                             |
| **Keys via frontend form**           | Allows judges to test with their own keys, no server storage                                          |

### Data Flow

```
User Input (API Keys via Form)
    ↓
Backend Fetches Campaigns from Klaviyo
    ↓
Compute Summary Statistics
    ↓
Format Prompt for AI
    ↓
AI (Groq) Generates Insights
    ↓
Parse JSON Response
    ↓
Frontend Renders Dashboard with Charts
```

---

## 🤖 How We Used AI

### AI-Powered Analysis Pipeline

The core innovation of this project is using **Groq's Llama 3.1 70B** to transform raw campaign metrics into actionable insights:

#### 1. Data Preparation

- Aggregate campaign metrics (open rates, click rates, recipients)
- Calculate summary statistics to provide context
- Format data into structured prompts for the LLM

#### 2. Prompt Engineering

We designed a multi-part prompt that instructs the AI to:

- Analyze performance across multiple campaigns
- Identify patterns and trends
- Generate specific, actionable recommendations
- Output structured JSON for consistent parsing

**Example prompt structure:**

```python
You are analyzing {total_campaigns} email campaigns with {total_recipients} recipients.
Average open rate: {avg_open_rate}% (industry benchmark: 15-25%)
Average click rate: {avg_click_rate}% (industry benchmark: 2-5%)

Analyze these campaigns and provide:
1. Executive summary (2-3 sentences)
2. Key insights (3-5 findings)
3. Recommendations (3-5 actionable improvements)
```

#### 3. AI Provider Selection: Why Groq?

**We chose Groq over OpenAI/Claude for three key reasons:**

1. **Cost** - Completely free with generous rate limits (30 req/min)

   - Makes the tool accessible to everyone
   - No credit card required for judges to test

2. **Speed** - 3-5 second analysis vs 8-10 seconds for competitors

   - Better user experience
   - Llama 3.1 70B runs on optimized hardware

3. **Quality** - Comparable insights to GPT-3.5/Claude
   - Proper JSON formatting
   - Detailed, actionable recommendations

#### 4. Backend Multi-Provider Architecture

While the frontend is restricted to Groq for hackathon simplicity, the **backend supports three providers**:

```python
# analyzer.py
async def _call_groq(self, prompt: str) -> str:
    """Groq API call using Llama 3.1 70B"""

async def _call_openai(self, prompt: str) -> str:
    """OpenAI API call using GPT-3.5 Turbo"""

async def _call_claude(self, prompt: str) -> str:
    """Claude API call using Sonnet 4"""
```

This design allows future expansion to other LLMs without changing the frontend.

#### 5. Response Parsing & Error Handling

Challenge: LLMs sometimes return malformed JSON or add markdown formatting.

**Solution:**

- Strip markdown code fences (```json)
- Robust JSON parsing with fallbacks
- Validate required fields before sending to frontend

````python
# Clean and parse AI response
clean_text = response.strip().replace('```json', '').replace('```', '')
parsed = json.loads(clean_text)

# Validate structure
required_fields = ['overall_summary', 'key_insights', 'recommendations']
if not all(field in parsed for field in required_fields):
    raise ValueError("Invalid AI response structure")
````

#### 6. AI Effectiveness Metrics

**What makes our AI implementation effective:**

✅ **Contextual Analysis** - AI receives pre-computed statistics, reducing hallucination  
✅ **Structured Output** - JSON format ensures consistent frontend rendering  
✅ **Industry Benchmarks** - Prompts include 15-25% open rate benchmarks for comparison  
✅ **Specific Recommendations** - AI generates actionable advice, not generic tips  
✅ **Demo Mode** - Pre-written AI responses for testing without API calls

**Example output:**

```json
{
  "overall_summary": "Campaigns show solid engagement with 23.8% average open rate...",
  "key_insights": [
    "Campaigns with emoji in subject lines achieve 15% higher open rates",
    "Flash sales generate highest click rates (6.2% avg)"
  ],
  "recommendations": [
    "Test more emojis in subject lines based on campaign type",
    "Increase urgency messaging for promotional campaigns"
  ]
}
```

---

## 📡 Klaviyo API Integration

### APIs Used

This project integrates with the following Klaviyo REST API v2024-10-15 endpoints:

#### 1. **Campaigns Endpoint**
- **Endpoint:** `GET /api/campaigns/`
- **Purpose:** Fetch email campaign list
- **Implementation:**
```python
  # Filter for email campaigns only (required by API)
  response = await client.get(
      f"{BASE_URL}/campaigns/?filter=equals(messages.channel,'email')"
  )
```
- **Key Challenge:** Required channel filter (email/SMS/push) - see Technical Challenges

#### 2. **Campaign Messages Endpoint**
- **Endpoint:** `GET /api/campaign-messages/`
- **Purpose:** Fetch detailed metrics for each campaign
- **Implementation:**
```python
  # Fetch all messages, filter client-side for reliability
  messages_response = await client.get(f"{BASE_URL}/campaign-messages/")
  # Filter by campaign ID in Python to avoid URL encoding issues
```

### Authentication

- **Method:** Private API Key (`pk_` prefix)
- **Header:** `Authorization: Klaviyo-API-Key {api_key}`
- **Permissions Required:**
  - `campaigns:read` - Access campaign data
  - `metrics:read` - Access performance metrics

### Integration Approach

**Why we fetch client-side instead of server-side pagination:**
1. Klaviyo's bracket notation (`page[size]=10`) conflicted with httpx URL encoding
2. For 10-20 campaigns, fetching all and filtering in Python is faster and more reliable
3. Simplified error handling and eliminated encoding edge cases

**Data Flow:**
```
Klaviyo API → httpx (Python) → Filter/Sort → Aggregate Stats → AI Analysis → Frontend
```

See "Technical Challenges" section for detailed problem-solving on API integration.

---

## 💻 Setup Instructions (Windows PowerShell)

### Prerequisites

- **Python 3.9+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **Git** - [Download](https://git-scm.com/)

### ⚠️ Important: .gitignore Setup

The project includes a `.gitignore` file that prevents sensitive files (like `.env`) from being committed. **Verify it's working before committing:**

```powershell
git status
# Make sure .env is NOT listed in untracked files
```

### Step 1: Clone Repository

```powershell
git clone <repository-url>
cd klaviyo-campaign-analyzer
```

### Step 2: Backend Setup

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Try method 1:
venv\Scripts\Activate.ps1

# If you get execution policy error, run this ONCE:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then try activating again

# Install dependencies
pip install -r requirements.txt

# Start backend server
python main.py
```

**Expected output:**

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**Troubleshooting:**

- **"Python not found":** Try `py` or `python3` instead of `python`
- **"Pip not found":** Use `python -m pip install -r requirements.txt`
- **Virtual environment issues:** Skip venv and install globally: `pip install fastapi uvicorn httpx python-dotenv pydantic`
- **Port 8000 already in use:** Kill the process or use a different port

### Step 3: Frontend Setup (New Terminal)

```powershell
# Open NEW PowerShell window
cd klaviyo-campaign-analyzer\frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

**Expected output:**

```
VITE v5.x.x  ready in xxx ms
➜  Local:   http://localhost:5173/
```

### Step 4: Get API Keys

#### Klaviyo API Key (Required)

1. Go to https://www.klaviyo.com
2. Navigate to **Settings → API Keys**
3. Click **"Create Private API Key"**
4. Enable permissions:
   - ☑ **Campaigns → Read**
   - ☑ **Metrics → Read**
5. Copy the key (starts with `pk_`)

**Important:** Must be a PRIVATE key (`pk_`), not public (`pk_public`)

#### Groq API Key (FREE - Required)

1. Go to https://console.groq.com
2. Sign up (no credit card required!)
3. Navigate to **API Keys**
4. Click **"Create API Key"**
5. Copy the key (starts with `gsk_`)

### Step 5: Test Your Klaviyo Key (Optional but Recommended)

```powershell
# In backend directory
python test_klaviyo_key.py

# Enter your Klaviyo key when prompted
```

This script verifies:

- ✅ Key format is correct
- ✅ Authentication works
- ✅ Campaigns are accessible

### Step 6: Use the Application

1. Open http://localhost:5173 in your browser
2. Enter your Klaviyo API key
3. AI Provider is set to **"Groq (FREE - Recommended)"** (only option)
4. Enter your Groq API key
5. Set campaigns to analyze (5-10 recommended)
6. Click **"Analyze Campaigns"**

**Or try Demo Mode:**

- Click **"🎭 View Demo with Sample Data"**
- No API keys needed!

---

## 🔧 Environment Variables (Optional)

The `.env` file in the backend directory is **optional** and can be used for development convenience.

### Current Behavior

By default, the application accepts API keys through the **frontend form**. This design allows:

- Judges to test with their own keys
- No server-side key storage
- Easier demonstrations

### Using .env for Development

If you want to store keys locally for faster testing:

```bash
# backend/.env
GROQ_API_KEY=your_groq_key_here
KLAVIYO_API_KEY=your_klaviyo_key_here
```

**⚠️ IMPORTANT:** The current application does **not** read from `.env` by default. Keys must be entered through the frontend form. To enable environment variable usage, you would need to modify `backend/main.py`.

---

## 🚀 Usage

### Analyzing Real Campaigns

1. **Enter API Keys**

   - Klaviyo Private API Key (starts with `pk_`)
   - Groq API Key (starts with `gsk_`)

2. **Configure Analysis**

   - Groq is pre-selected (only option in UI)
   - Choose number of campaigns (5-20)

3. **View Results**
   - Summary statistics (total campaigns, recipients, avg rates)
   - AI insights (key findings, patterns)
   - Recommendations (actionable improvements)
   - Performance charts (open rates, click rates)
   - Campaign details table

### Demo Mode

Perfect for presentations, testing, or when you don't have API keys.

**How to Use:**

1. Click **"🎭 View Demo with Sample Data"**
2. Dashboard loads instantly with 10 realistic campaigns
3. See full analysis with charts and AI insights

**What Demo Mode Provides:**

- **10 realistic campaigns** - Holiday sales, cart abandonment, welcome series
- **Varied performance** - Open rates 12-35%, click rates 1.5-8%
- **AI insights** - Pre-written analysis mimicking real AI output
- **Full visualizations** - All charts and tables populated

**Use Cases:**

- Presentations without live API dependencies
- Testing UI changes without API calls
- Creating consistent screenshots for documentation
- Demoing to judges who don't have Klaviyo accounts

---

## 🤖 AI Provider Information

### Frontend (User Interface)

The dropdown is **intentionally limited to Groq only** for this hackathon submission to:

- Ensure completely free operation
- Simplify the demo experience
- Avoid API costs during judging
- Provide consistent performance

### Backend (Code Implementation)

The backend **fully supports all three providers**:

- `_call_groq()` - Llama 3.1 70B (FREE, fast, excellent quality)
- `_call_openai()` - GPT-3.5 Turbo (requires paid API)
- `_call_claude()` - Claude Sonnet 4 (requires paid API)

**To Enable Other Providers:**
If you want to test with OpenAI or Claude in production:

1. Uncomment lines 119-120 in `frontend/src/App.jsx`
2. Add the additional options to the select dropdown:
   ```jsx
   <option value="openai">OpenAI (GPT-3.5)</option>
   <option value="claude">Claude (Paid)</option>
   ```

---

## 🔧 Development Log: Technical Challenges

### Challenge 1: Klaviyo API Parameter Encoding

**Problem:**  
Klaviyo's API uses bracket notation for parameters (`page[size]=10`), but the `httpx` library automatically URL-encoded brackets to `%5B` and `%5D`, causing 400 Bad Request errors:

```
"detail": "'page_size' is not a valid field for the resource 'campaign'."
```

**Attempts:**

1. ❌ Using `params={"page[size]": 10}` dictionary - httpx encoded brackets
2. ❌ Manual URL construction `f"...?page[size]={limit}"` - httpx still encoded
3. ⚠️ Removing pagination entirely - hit new channel filter requirement

**Solution:**  
Remove pagination parameters completely and handle client-side:

```python
# Fetch ALL email campaigns (with required channel filter)
response = await client.get(
    f"{BASE_URL}/campaigns/?filter=equals(messages.channel,'email')"
)
campaigns = response.json().get("data", [])

# Sort and slice client-side
campaigns.sort(key=lambda x: x.get("attributes", {}).get("send_time"), reverse=True)
return campaigns[:limit]
```

**Why This Works:**

- No bracket notation in URL - avoids encoding issues
- Simple string filter format that httpx doesn't mangle
- Client-side processing gives us full control
- For 10-20 campaigns, performance is excellent

**Time Investment:** ~4.5 hours (debugging, research, implementation)

---

### Challenge 2: Required Channel Filter

**Problem:**  
Even without pagination, API returned 400 error:

```
"detail": "A channel filter is required to list campaigns. Please provide either ?filter=..."
```

**Root Cause:**  
Klaviyo API changed to require channel specification (email/SMS/push). Not well-documented in older tutorials.

**Solution:**  
Add channel filter to explicitly request email campaigns:

```python
url = f"{BASE_URL}/campaigns/?filter=equals(messages.channel,'email')"
```

This became part of our final working solution. The requirement forces developers to be explicit about which campaign type they want, improving API clarity and preventing accidental cross-channel data mixing.

---

### Challenge 3: Campaign Messages Filtering

**Problem:**  
Same encoding issues when filtering campaign messages:

```python
# ❌ Failed
params={"filter": f"equals(campaign.id,'{campaign_id}')"}
```

**Solution:**  
Fetch all messages, filter client-side:

```python
# ✅ Works
messages_response = await client.get(f"{BASE_URL}/campaign-messages/")
all_messages = messages_response.json().get("data", [])

# Filter in Python
messages = [
    msg for msg in all_messages
    if msg.get("relationships", {}).get("campaign", {}).get("data", {}).get("id") == campaign_id
]
```

**Trade-off:** Uses more bandwidth but completely reliable.

---

### Challenge 4: API Key Validation

**Problem:**  
We needed a way to test our API Key was valid for our specific use cases.

**Solution:**  
Added validation in `klaviyo_client.py`:

```python
if not api_key.startswith("pk_"):
    raise ValueError("Invalid Klaviyo API key format")

if api_key.startswith("pk_public"):
    raise ValueError(
        "Invalid Klaviyo API key. Must be a PRIVATE key starting with 'pk_'. "
        "Public keys (starting with 'pk_public') won't work for this app."
    )
```

Created `test_klaviyo_key.py` to help users verify their keys before using the full app.

---

### Challenge 5: Demo Data Realism

**Problem:**  
Initial demo data looked too perfect/artificial.

**Solution:**

- Used industry-standard metric ranges (open rates 12-35%, click rates 1.5-8%)
- Added realistic variability across campaigns
- Created paired campaign names and subject lines
- Calculated dependent metrics (opens = recipients × open_rate)
- Spread send times across 30 days

Result: Demo data indistinguishable from real campaigns.

---

### Challenge 6: Chart.js Integration

**Problem:**  
Needed proper React integration for Chart.js to avoid direct DOM manipulation.

**Solution:**  
Used `react-chartjs-2` wrapper library:

- Provides React components (`<Bar>`, `<Line>`)
- Handles lifecycle and updates properly
- Works seamlessly with React state

**Dependencies:**

- `chart.js@4.4.0` - Core charting library
- `react-chartjs-2@5.2.0` - React wrapper components

---

### Key Learnings

1. **HTTP Client Behavior** - Libraries like `httpx` try to be "helpful" by encoding URLs, even when manually constructed. Sometimes the simple solution (fetch more, process locally) beats fighting with encoding.

2. **API Documentation Changes** - Klaviyo's API evolved but many online examples don't reflect new requirements. Always test against live API and read error messages carefully.

3. **Pragmatic Solutions** - For a hackathon with 10-20 campaigns, client-side processing is simpler, more maintainable, and actually faster than complex server-side filtering.

4. **Test-Driven Debugging** - Creating `test_klaviyo_key.py` to isolate API issues from application logic saved hours of debugging time.

5. **User Experience** - Adding demo mode eliminated API dependencies for presentations and made the project more accessible to judges.

6. **Library Selection** - Using proper wrapper libraries (react-chartjs-2) instead of direct DOM manipulation leads to cleaner, more maintainable code.

---

## 📁 Project Structure

```
klaviyo-campaign-analyzer/
├── backend/
│   ├── main.py                      # FastAPI server (4 endpoints)
│   ├── klaviyo_client.py            # Klaviyo API client
│   ├── analyzer.py                  # AI analysis (3 providers in backend)
│   ├── demo_data.py                 # Demo data generator
│   ├── test_klaviyo_key.py          # Key validation utility
│   ├── requirements.txt             # Python dependencies
│   └── .env                         # Environment variables (git ignored)
├── frontend/
│   ├── src/
│   │   ├── App.jsx                  # Main component (Groq only in UI)
│   │   ├── App.css                  # Main styling
│   │   ├── components/
│   │   │   ├── CampaignDashboard.jsx  # Results display
│   │   │   └── CampaignDashboard.css  # Dashboard styling
│   │   ├── lib/
│   │   │   └── api.js               # Backend API client
│   │   └── main.jsx                 # React entry point
│   ├── public/
│   ├── index.html
│   ├── package.json                 # Node dependencies
│   ├── package-lock.json
│   └── vite.config.js               # Vite configuration
├── .gitignore                       # Git ignore file (includes .env)
└── README.md                        # This file
```

---

## 🛠️ Built With

### Backend

- **Python 3.11**
- **FastAPI** - Modern async web framework
- **httpx** - Async HTTP client for API calls
- **Pydantic** - Data validation
- **python-dotenv** - Environment variable management

### Frontend

- **React 18** - UI framework
- **Vite 5** - Build tool and dev server
- **Chart.js 4.4** - Core charting library
- **react-chartjs-2 5.2** - React wrapper for Chart.js

### AI Provider

- **Groq** (Llama 3.1 70B) - FREE, fast, excellent quality
- Backend also supports:
  - **OpenAI** (GPT-3.5 Turbo)
  - **Claude** (Sonnet 4)

---

## 🎯 Features in Detail

### Summary Statistics

- Total campaigns analyzed
- Total recipients reached
- Average open rate (with industry benchmark: 15-25%)
- Average click rate (with industry benchmark: 2-5%)
- Top performing campaign identification

### AI-Generated Insights

- **Executive Summary** - Overall performance assessment
- **Key Insights** - 3-5 data-backed observations
- **Actionable Recommendations** - 3-5 specific improvements
- **What's Working** - Analysis of top performers with examples
- **Areas for Improvement** - Specific problems with metrics

### Visualizations

- **Open Rates Chart** - Bar chart comparing all campaigns
- **Click Rates Chart** - Bar chart showing engagement
- **Campaign Details Table** - Sortable table with all metrics
- **Performance Cards** - At-a-glance statistics with industry comparisons

### Error Handling

- Invalid API key detection with helpful messages
- Missing permissions warnings
- Rate limit handling
- Empty campaign handling
- Network error recovery
- Invalid JSON parsing fallbacks

---

## 🚀 Future Enhancements

### Scalability

- **Cursor-based pagination** - For accounts with 1000+ campaigns
- **Caching layer** - Store campaign data with TTL
- **Klaviyo webhooks** - Real-time updates
- **Background jobs** - Queue large analyses

### Features

- **A/B test analysis** - Compare variant performance
- **Time-series tracking** - Campaign performance trends
- **Segmentation insights** - Audience-specific recommendations
- **Export reports** - PDF/CSV download
- **Multi-account support** - Analyze multiple Klaviyo accounts
- **Automated scheduling** - Weekly/monthly reports
- **Slack integration** - Send insights to team channels

### AI Improvements

- **Historical learning** - Train on past campaign patterns
- **Predictive analysis** - Forecast campaign performance
- **Subject line generation** - AI-suggested subject lines
- **Content optimization** - Analyze email body content

### Additional Providers

- Enable OpenAI and Claude in frontend dropdown
- Add Anthropic's Haiku model support
- Support for local LLMs (Ollama)

---

## 🐛 Known Limitations

- **Campaign limit** - Fetches all campaigns then filters (fine for <100 campaigns)
- **No persistence** - Stateless operation, no result storage between sessions
- **Single account** - One Klaviyo account at a time
- **Email only** - No SMS or push notification support
- **No authentication** - API keys entered each time (by design for demo)
- **UI restricted** - Frontend only shows Groq (backend supports 3 providers)

---

## ❓ FAQ

**Q: Why only Groq in the dropdown?**  
A: For the hackathon, we wanted to ensure completely free operation and consistent performance. The backend supports all three providers - you can enable them by uncommenting lines in App.jsx.

**Q: Why do I need two API keys?**  
A: One for Klaviyo (to fetch your campaign data) and one for Groq (to generate AI insights).

**Q: Is my data stored anywhere?**  
A: No. The app is completely stateless. API keys and data are used only for the current analysis and not stored.

**Q: Can I use this with SMS campaigns?**  
A: Currently only email campaigns are supported. The channel filter is set to `'email'`.

**Q: What if I don't have any campaigns?**  
A: Use demo mode! Click "🎭 View Demo with Sample Data" to see how the analyzer works with realistic data.

**Q: Can I customize the demo data?**  
A: Yes! Edit `backend/demo_data.py` to change campaign names, metrics, or AI insights.

**Q: How long does analysis take?**  
A: Typically 3-10 seconds depending on number of campaigns. Groq is the fastest provider.

**Q: Do I need to set up the `.env` file?**  
A: No, it's optional. The app gets API keys through the frontend form by default.

**Q: I see test_klaviyo_key.py - what's it for?**  
A: It's a utility script to verify your Klaviyo API key works before using the full application. Run `python test_klaviyo_key.py` to test your key.

---

## 🙏 Acknowledgments

- **Klaviyo** - For providing the hackathon challenge and excellent API
- **Groq** - For free, fast LLM access with Llama 3.1
- **React & Vite** - For excellent development experience
- **Chart.js & react-chartjs-2** - For beautiful, simple data visualization

---

## About This README

This README was structured and formatted with assistance from Claude (Anthropic) based on my development notes and technical documentation. The architecture decisions, technical challenges, and implementation details are my own work.

---

_Made with ☕ and 🎵 for Klaviyo Winter 2026 Hackathon_
