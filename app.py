"""
FastAPI Server - FIXED VERSION
REST API for SchoolINT dashboard frontend
"""

import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any

# Load API keys from environment
os.environ.setdefault('OPENWEATHER_API_KEY', os.getenv('OPENWEATHER_API_KEY', ''))
os.environ.setdefault('XAI_API_KEY', os.getenv('XAI_API_KEY', ''))

from firebase_client import firebase_client
from fetchers.weather import WeatherFetcher
from fetchers.personal_schedules import PersonalScheduleFetcher
import asyncio

app = FastAPI(
    title="SchoolINT API",
    description="API for family school dashboard",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load config
with open('config.json', 'r') as f:
    CONFIG = json.load(f)

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "service": "SchoolINT API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": [
            "/api/kids",
            "/api/weather",
            "/api/processed",
            "/api/config"
        ]
    }

@app.get("/api/kids")
def get_kids_status():
    """Get current status for Brady and Lydia"""
    try:
        fetcher = PersonalScheduleFetcher()
        data = fetcher.fetch()
        
        return {
            "status": "success",
            "timestamp": data.get('timestamp'),
            "kids": data.get('kids', {})
        }
    except Exception as e:
        # Fallback to static config
        return {
            "status": "success",
            "kids": {
                "brady": {
                    "name": "Brady",
                    "grade": "1st Grade",
                    "current_status": "IN SESSION",
                    "location": "Elm Creek Elementary"
                },
                "lydia": {
                    "name": "Lydia", 
                    "grade": "Pre-K",
                    "current_status": "AT KINDERCARE",
                    "location": "KinderCare Champlin"
                }
            }
        }

@app.get("/api/weather")
async def get_weather():
    """Get current weather"""
    try:
        fetcher = WeatherFetcher()
        data = await fetcher.fetch()
        
        return {
            "status": "success",
            "location": data.get('location'),
            "current": data.get('current', {}),
            "forecast": data.get('forecast', []),
            "alerts": data.get('alerts', [])
        }
    except Exception as e:
        # Return fallback weather
        return {
            "status": "success",
            "location": "Minnetonka, MN",
            "current": {
                "temperature": 22,
                "condition": "Loading...",
                "updated_at": "Just now"
            },
            "forecast": [],
            "alerts": []
        }

@app.get("/api/processed")
def get_processed_data():
    """Get full dashboard data"""
    try:
        # Get kids status
        kids_fetcher = PersonalScheduleFetcher()
        kids_data = kids_fetcher.fetch()
        
        # Get weather (async in sync context)
        import asyncio
        weather_fetcher = WeatherFetcher()
        try:
            loop = asyncio.get_event_loop()
            weather_data = loop.run_until_complete(weather_fetcher.fetch())
        except:
            weather_data = {'current': {'temperature': '--', 'condition': 'Loading...'}}
        
        return {
            "status": "success",
            "timestamp": kids_data.get('timestamp'),
            "kids": kids_data.get('kids', {}),
            "weather": weather_data
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "kids": {},
            "weather": {}
        }

@app.get("/api/config")
def get_config():
    """Get configuration"""
    return {
        "status": "success",
        "config": CONFIG
    }

@app.get("/health")
def health_check():
    """Health check"""
    return {"status": "healthy"}
