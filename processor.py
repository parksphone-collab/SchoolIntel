"""
Data Processor
Processes raw data into dashboard-friendly format
Includes Grok/xAI integration stub
"""

import os
import json
from datetime import datetime
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class DataProcessor:
    def __init__(self):
        self.xai_api_key = os.getenv('XAI_API_KEY')
    
    def process(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process all raw data into dashboard format"""
        processed = {
            'timestamp': datetime.now().isoformat(),
            'kids': {},
            'weather': {},
            'alerts': [],
            'events': [],
            'summaries': {}
        }
        
        # Process kid schedules
        if 'personal_schedules' in raw_data:
            processed['kids'] = raw_data['personal_schedules'].get('kids', {})
        
        # Process weather
        if 'weather' in raw_data:
            processed['weather'] = self._process_weather(raw_data['weather'])
        
        # Generate AI insights (stub)
        processed['summaries'] = self._generate_summaries(raw_data)
        
        return processed
    
    def _process_weather(self, weather_data: Dict) -> Dict:
        """Process weather data for display"""
        current = weather_data.get('current', {})
        forecast = weather_data.get('forecast', [])
        
        return {
            'current': {
                'temp': current.get('temperature', '--'),
                'feels_like': current.get('feels_like', '--'),
                'condition': current.get('condition', 'Unknown'),
                'icon': current.get('icon', '01d'),
                'humidity': current.get('humidity', '--'),
                'wind': current.get('wind_speed', '--'),
                'updated': current.get('updated_at', 'Unknown')
            },
            'forecast': forecast[:5],  # Next 5 days
            'alerts': weather_data.get('alerts', [])
        }
    
    def _generate_summaries(self, raw_data: Dict) -> Dict:
        """Generate AI-powered summaries (stub for Grok integration)"""
        summaries = {
            'weather_summary': '',
            'school_updates': '',
            'schedule_insights': ''
        }
        
        # If xAI key is available, call Grok API
        if self.xai_api_key:
            try:
                summaries = self._call_grok_api(raw_data)
            except Exception as e:
                print(f"Grok API error: {e}")
                summaries = self._generate_mock_summaries(raw_data)
        else:
            summaries = self._generate_mock_summaries(raw_data)
        
        return summaries
    
    def _call_grok_api(self, raw_data: Dict) -> Dict:
        """Call xAI Grok API for insights (implement when key available)"""
        import requests
        
        # This is a placeholder — implement actual Grok API call
        # when you have the xAI API key
        
        prompt = self._build_grok_prompt(raw_data)
        
        # Stub response
        return {
            'weather_summary': 'AI analysis pending — add xAI API key to .env',
            'school_updates': 'AI analysis pending — add xAI API key to .env',
            'schedule_insights': 'AI analysis pending — add xAI API key to .env'
        }
    
    def _build_grok_prompt(self, raw_data: Dict) -> str:
        """Build prompt for Grok API"""
        weather = raw_data.get('weather', {})
        schedules = raw_data.get('personal_schedules', {})
        
        prompt = f"""Analyze this school family data and provide brief insights:

Weather: {json.dumps(weather.get('current', {}), indent=2)}

Brady's Status: {json.dumps(schedules.get('kids', {}).get('brady', {}), indent=2)}
Lydia's Status: {json.dumps(schedules.get('kids', {}).get('lydia', {}), indent=2)}

Provide:
1. Weather summary for the day
2. Any school-related alerts or reminders
3. Schedule insights (conflicts, transportation notes, etc.)

Format as JSON with keys: weather_summary, school_updates, schedule_insights"""
        
        return prompt
    
    def _generate_mock_summaries(self, raw_data: Dict) -> Dict:
        """Generate placeholder summaries"""
        weather = raw_data.get('weather', {})
        current_temp = weather.get('current', {}).get('temperature', '--')
        condition = weather.get('current', {}).get('condition', 'Unknown')
        
        return {
            'weather_summary': f'Currently {current_temp}°F and {condition}. Nice day for school!',
            'school_updates': 'No new updates from Elm Creek Elementary or ISD 279.',
            'schedule_insights': 'Brady has Shinobi Parkour at 5:30 PM today. Lydia has gymnastics at 7:15 PM.'
        }

# For direct testing
if __name__ == '__main__':
    processor = DataProcessor()
    
    # Mock raw data
    mock_data = {
        'weather': {
            'current': {'temperature': 72, 'condition': 'Sunny'},
            'forecast': []
        },
        'personal_schedules': {
            'kids': {
                'brady': {'current_status': 'IN SESSION'},
                'lydia': {'current_status': 'AT KINDERCARE'}
            }
        }
    }
    
    result = processor.process(mock_data)
    print(json.dumps(result, indent=2))
