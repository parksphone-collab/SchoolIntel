"""
FastAPI Server
REST API for SchoolINT dashboard frontend
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
import json

import os
os.environ['OPENWEATHER_API_KEY'] = 'd38f3769457f5c782858c6bbb8f29a56'

from firebase_client import firebase_client

app = FastAPI(
    title="SchoolINT API",
    description="API for family school dashboard",
    version="1.0.0"
)

# Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "service": "SchoolINT API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": [
            "/api/raw",
            "/api/processed",
            "/api/config"
        ]
    }

@app.get("/api/raw")
def get_raw_data(source: str = None, limit: int = 10):
    """
    Get latest raw data from Firestore
    
    - **source**: Filter by data source (e.g., 'weather', 'personal_schedules')
    - **limit**: Number of records to return (default: 10)
    """
    try:
        data = firebase_client.get_latest_raw_data(source=source, limit=limit)
        return {
            "status": "success",
            "count": len(data),
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/processed")
def get_processed_data(limit: int = 1):
    """
    Get latest processed data (dashboard-ready)
    
    - **limit**: Number of records to return (default: 1, the latest)
    """
    try:
        data = firebase_client.get_latest_processed_data(limit=limit)
        return {
            "status": "success",
            "count": len(data),
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kids")
def get_kids_status():
    """Get current status for all kids (convenience endpoint)"""
    try:
        data = firebase_client.get_latest_processed_data(limit=1)
        if not data:
            return {
                "status": "success",
                "kids": {}
            }
        
        kids_data = data[0].get('data', {}).get('kids', {})
        return {
            "status": "success",
            "timestamp": data[0].get('timestamp'),
            "kids": kids_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/weather")
def get_weather():
    """Get current weather (convenience endpoint)"""
    try:
        data = firebase_client.get_latest_processed_data(limit=1)
        if not data:
            return {
                "status": "success",
                "weather": {}
            }
        
        weather_data = data[0].get('data', {}).get('weather', {})
        return {
            "status": "success",
            "timestamp": data[0].get('timestamp'),
            "weather": weather_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
def get_config():
    """Get current configuration"""
    try:
        config = firebase_client.get_config()
        if not config:
            # Load from file if not in DB
            with open('config.json', 'r') as f:
                config = json.load(f)
        
        return {
            "status": "success",
            "config": config
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/config")
def update_config(config_update: Dict[str, Any]):
    """
    Update configuration
    
    Pass partial config to update specific fields
    """
    try:
        # Get current config
        current = firebase_client.get_config()
        if not current:
            with open('config.json', 'r') as f:
                current = json.load(f)
        
        # Merge updates
        current.update(config_update)
        
        # Save to Firebase
        firebase_client.update_config(current)
        
        # Also save to file as backup
        with open('config.json', 'w') as f:
            json.dump(current, f, indent=2)
        
        return {
            "status": "success",
            "message": "Configuration updated",
            "config": current
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "firebase_connected": not firebase_client.mock_mode
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
