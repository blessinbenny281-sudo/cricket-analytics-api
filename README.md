# 🏏 Cricket Analytics API

A **100% legal** cricket analytics API built on [Cricsheet.org](https://cricsheet.org) open data (CC BY 4.0).

No scraping. No legal risk. Real data. Real income.

---

## 📦 What's Inside

| File | Purpose |
|------|---------|
| `main.py` | FastAPI app with all endpoints |
| `setup_data.py` | Downloads Cricsheet data (run once) |
| `requirements.txt` | Python dependencies |

---

## 🚀 Run Locally (Step by Step)

### Step 1 — Install Python
Download from https://python.org (Python 3.10+)

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Download data (one time only)
```bash
python setup_data.py
```
This downloads free ball-by-ball data from cricsheet.org.
Takes 2-5 minutes depending on your internet.

### Step 4 — Start the API
```bash
uvicorn main:app --reload
```

### Step 5 — Open your browser
Go to: http://localhost:8000/docs

You'll see a beautiful interactive API documentation page.
Test every endpoint right there in the browser!

---

## 🌐 API Endpoints

| Endpoint | What it does |
|----------|-------------|
| `GET /player/batting?player=V Kohli&format=t20` | Player batting stats |
| `GET /player/bowling?player=JJ Bumrah&format=t20` | Player bowling stats |
| `GET /team/stats?team=India&format=t20` | Team overall record |
| `GET /team/head-to-head?team1=India&team2=Australia&format=t20` | H2H record |
| `GET /matches/results?team=India&format=t20` | Recent results |
| `GET /leaderboard/batting?format=ipl` | Top batters |
| `GET /leaderboard/bowling?format=odi` | Top bowlers |
| `GET /analytics/win-factors?format=t20` | Toss/bat-first analytics |

### Supported formats
- `t20` — International T20s
- `odi` — One Day Internationals
- `test` — Test matches
- `ipl` — Indian Premier League

---

## ☁️ Deploy for FREE (So RapidAPI can reach it)

### Option A — Railway.app (Easiest, recommended)
1. Create free account at https://railway.app
2. Connect your GitHub
3. Upload this folder to a GitHub repo
4. Click "Deploy from GitHub" in Railway
5. Your API gets a public URL like: `https://cricket-api.railway.app`

### Option B — Render.com
1. Create free account at https://render.com
2. New → Web Service → Connect GitHub repo
3. Build command: `pip install -r requirements.txt && python setup_data.py`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port 8000`

### Option C — Fly.io
```bash
fly launch
fly deploy
```

---

## 💰 How to Make Money — Publish on RapidAPI

### Step 1 — Get a public URL (deploy above)

### Step 2 — Go to https://rapidapi.com/provider
Sign up as an API provider (free)

### Step 3 — Add your API
- Base URL: your deployed URL
- Add each endpoint
- Write descriptions

### Step 4 — Set pricing tiers

| Plan | Price | Requests/month |
|------|-------|---------------|
| Free | $0 | 100 |
| Basic | $9.99 | 5,000 |
| Pro | $29.99 | 25,000 |
| Ultra | $79.99 | Unlimited |

### Step 5 — Market it
- Post in r/cricket, r/cricketfantasy on Reddit
- Share in cricket developer communities
- Fantasy cricket app developers are your best customers

### Realistic Monthly Earnings
- 50 Basic subscribers = ~$375/month (after RapidAPI's 25% cut)
- 100 Pro subscribers = ~$2,250/month
- During IPL season — 3-5x more traffic

---

## 📊 What Makes This API Special (Your USP)

Unlike Cricbuzz scrapers:
✅ 100% legal — cricsheet.org is openly licensed
✅ Won't get taken down
✅ Ball-by-ball data — deeper than score APIs
✅ Analytics layer — not just raw data
✅ Covers IPL, T20I, ODI, Tests

---

## 📜 License & Attribution

Data from [Cricsheet.org](https://cricsheet.org) by Stephen Rushe, licensed CC BY 4.0.
You must credit Cricsheet when publishing your API (e.g., in your RapidAPI description).

Your analytics code (this API) is your own.
