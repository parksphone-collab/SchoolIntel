# Render.com Deployment Configuration

## Build & Deploy

### 1. Create Render Account
- Go to https://render.com
- Sign up with GitHub (uses your parksphone-collab account)
- Click "New Web Service"

### 2. Connect Repository
- Select: `parksphone-collab/SchoolIntel`
- Branch: `main`

### 3. Configure Service
- **Name:** schoolint-dashboard
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
- **Plan:** Free

### 4. Environment Variables (Add these in Render dashboard)
```
OPENWEATHER_API_KEY=d38f3769457f5c782858c6bbb8f29a56
XAI_API_KEY=xai-bRKaRW0sBwqr1DE3m4Mno2PylhXkf37nYTgBRqbRO2tZpMdqXiUQdrvKXhFrv3bsvUKtEwMg6i87n6c2
FIREBASE_CREDENTIALS_PATH=mock
```

### 5. Deploy
- Click "Create Web Service"
- Render will build and deploy automatically
- URL will be: `https://schoolint-dashboard.onrender.com`

## API Cost Estimates

| Service | Free Tier | Daily Calls | Monthly Cost |
|---------|-----------|-------------|--------------|
| **OpenWeatherMap** | 1,000 calls/day | ~144 (every 10 min) | **FREE** |
| **xAI/Grok** | $5 free credit | Variable | ~$0.50-2.00/month |
| **Render Hosting** | Free tier | N/A | **FREE** |

**Daily API Usage:**
- Weather: 144 calls/day (every 10 min × 24 hrs)
- Grok: ~10-20 calls/day (if AI summaries enabled)

**Total Monthly Estimate: $0-2** (mostly free!)
