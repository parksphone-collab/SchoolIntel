"""
Weather Fetcher
Gets current weather and forecast from OpenWeatherMap
All times in CST, temperatures in °F
"""

import os
import requests
from datetime import datetime
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

class WeatherFetcher:
    def __init__(self):
        self.api_key = os.getenv('OPENWEATHER_API_KEY')
        self.lat = os.getenv('WEATHER_LAT', '44.9212')
        self.lon = os.getenv('WEATHER_LON', '-93.4687')
        self.location = os.getenv('WEATHER_LOCATION', 'Minnetonka,MN')
        self.base_url = "https://api.openweathermap.org/data/2.5"
        
    def fetch(self) -> Dict[str, Any]:
        """Fetch current weather and 5-day forecast"""
        try:
            if not self.api_key:
                print("⚠️  No OpenWeather API key found — using mock data")
                return self._get_mock_data()
            
            # Current weather
            current = self._fetch_current()
            
            # 5-day forecast
            forecast = self._fetch_forecast()
            
            # Weather alerts
            alerts = self._fetch_alerts()
            
            return {
                'timestamp': datetime.now().isoformat(),
                'location': self.location,
                'current': current,
                'forecast': forecast,
                'alerts': alerts
            }
            
        except Exception as e:
            print(f"❌ Weather fetch error: {e}")
            return self._get_mock_data()
    
    def _fetch_current(self) -> Dict[str, Any]:
        """Fetch current weather conditions"""
        url = f"{self.base_url}/weather"
        params = {
            'lat': self.lat,
            'lon': self.lon,
            'appid': self.api_key,
            'units': 'imperial'  # Fahrenheit
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        return {
            'temperature': round(data['main']['temp']),
            'feels_like': round(data['main']['feels_like']),
            'humidity': data['main']['humidity'],
            'condition': data['weather'][0]['description'].title(),
            'icon': data['weather'][0]['icon'],
            'wind_speed': round(data['wind']['speed']),
            'updated_at': datetime.now().strftime('%I:%M %p CST')
        }
    
    def _fetch_forecast(self) -> list:
        """Fetch 5-day forecast"""
        url = f"{self.base_url}/forecast"
        params = {
            'lat': self.lat,
            'lon': self.lon,
            'appid': self.api_key,
            'units': 'imperial'
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        # Process forecast — take one reading per day (noon)
        daily_forecasts = {}
        for item in data['list']:
            date = item['dt_txt'].split()[0]
            hour = int(item['dt_txt'].split()[1].split(':')[0])
            
            # Use noon forecast for each day
            if hour == 12 or date not in daily_forecasts:
                daily_forecasts[date] = {
                    'date': datetime.strptime(date, '%Y-%m-%d').strftime('%m/%d/%Y'),
                    'day': datetime.strptime(date, '%Y-%m-%d').strftime('%A'),
                    'high': round(item['main']['temp_max']),
                    'low': round(item['main']['temp_min']),
                    'condition': item['weather'][0]['description'].title(),
                    'icon': item['weather'][0]['icon']
                }
        
        # Return next 5 days
        return list(daily_forecasts.values())[:5]
    
    def _fetch_alerts(self) -> list:
        """Fetch weather alerts (using One Call API)"""
        try:
            url = "https://api.openweathermap.org/data/3.0/onecall"
            params = {
                'lat': self.lat,
                'lon': self.lon,
                'appid': self.api_key,
                'units': 'imperial',
                'exclude': 'minutely,hourly,daily'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            alerts = data.get('alerts', [])
            return [
                {
                    'event': alert.get('event', 'Weather Alert'),
                    'description': alert.get('description', ''),
                    'start': datetime.fromtimestamp(alert.get('start', 0)).strftime('%I:%M %p'),
                    'end': datetime.fromtimestamp(alert.get('end', 0)).strftime('%I:%M %p')
                }
                for alert in alerts
            ]
            
        except Exception as e:
            print(f"⚠️  Could not fetch alerts: {e}")
            return []
    
    def _get_mock_data(self) -> Dict[str, Any]:
        """Return mock weather data for testing"""
        return {
            'timestamp': datetime.now().isoformat(),
            'location': self.location,
            'current': {
                'temperature': 72,
                'feels_like': 74,
                'humidity': 65,
                'condition': 'Partly Cloudy',
                'icon': '02d',
                'wind_speed': 8,
                'updated_at': datetime.now().strftime('%I:%M %p CST')
            },
            'forecast': [
                {'date': '02/05/2026', 'day': 'Thursday', 'high': 75, 'low': 58, 'condition': 'Sunny', 'icon': '01d'},
                {'date': '02/06/2026', 'day': 'Friday', 'high': 73, 'low': 56, 'condition': 'Cloudy', 'icon': '03d'},
                {'date': '02/07/2026', 'day': 'Saturday', 'high': 70, 'low': 55, 'condition': 'Partly Cloudy', 'icon': '02d'},
                {'date': '02/08/2026', 'day': 'Sunday', 'high': 68, 'low': 52, 'condition': 'Rainy', 'icon': '10d'},
                {'date': '02/09/2026', 'day': 'Monday', 'high': 71, 'low': 54, 'condition': 'Sunny', 'icon': '01d'}
            ],
            'alerts': []
        }

# For direct testing
if __name__ == '__main__':
    fetcher = WeatherFetcher()
    data = fetcher.fetch()
    print(json.dumps(data, indent=2))
