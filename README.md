# SchoolINT Dashboard Pipeline

Personal school data pipeline for family dashboard.

## Overview
Automated data collection and processing for:
- Weather (current + forecast)
- School updates (ISD 279, Elm Creek Elementary)
- Social media (X/Twitter)
- Lunch menus
- Calendar events
- Personal schedules (Brady & Lydia)

## Architecture
- **Python 3.10+** with FastAPI
- **Firebase Firestore** for data storage
- **Modular fetchers** per data source
- **Scheduled pipeline** with configurable frequencies
- **REST API** for frontend integration

## Quick Start
```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python pipeline.py  # Run pipeline
uvicorn app:app --host 0.0.0.0 --port 8000  # Start API server
```

## Config
Edit `config.json` to customize:
- Kid schedules
- School details
- API settings

## API Endpoints
- `GET /api/raw` - Latest raw data
- `GET /api/processed` - Latest processed data
- `GET /api/config` - Current configuration
- `POST /api/config` - Update configuration

## Data Sources
| Source | Method | Frequency |
|--------|--------|-----------|
| Weather | OpenWeatherMap API | 10 min |
| X Posts | Twitter API | 15-60 min |
| YouTube | RSS feed | Daily |
| School Site | Scraping | Multiple/day |
| Lunch Menu | MealViewer | Monthly |
| Calendar | Scraping | Weekly |

## Docker
```bash
docker build -t schoolint .
docker run -p 8000:8000 --env-file .env schoolint
```

---
*Built with 💜 for Brady & Lydia*
