"""
SchoolINT Pipeline
Main orchestrator for data fetching and processing
"""

import json
import time
import schedule
from datetime import datetime
from typing import Dict, Any

# Import fetchers
from fetchers.weather import WeatherFetcher
from fetchers.personal_schedules import PersonalScheduleFetcher

# Import processor and firebase
from processor import DataProcessor
from firebase_client import firebase_client

class SchoolINTPipeline:
    def __init__(self, config_path: str = 'config.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        # Initialize fetchers
        self.fetchers = {
            'weather': WeatherFetcher(),
            'personal_schedules': PersonalScheduleFetcher(config_path)
            # Add more fetchers here as they're implemented
        }
        
        self.processor = DataProcessor()
        self.running = False
        
        print("🎓 SchoolINT Pipeline initialized")
        print(f"   Kids: {[k['name'] for k in self.config['kids'].values()]}")
        print(f"   Sources: {list(self.config['data_sources'].keys())}")
    
    def fetch_all(self) -> Dict[str, Any]:
        """Fetch data from all enabled sources"""
        raw_data = {}
        sources_config = self.config['data_sources']
        
        print(f"\n🔄 Fetching data at {datetime.now().strftime('%I:%M %p %Z')}")
        
        # Weather
        if sources_config.get('weather', {}).get('enabled'):
            print("  🌦️  Fetching weather...")
            raw_data['weather'] = self.fetchers['weather'].fetch()
            firebase_client.write_raw_data('weather', raw_data['weather'])
        
        # Personal schedules (always fetch — needed for current status)
        print("  📅 Fetching personal schedules...")
        raw_data['personal_schedules'] = self.fetchers['personal_schedules'].fetch()
        firebase_client.write_raw_data('personal_schedules', raw_data['personal_schedules'])
        
        # Add more fetchers here:
        # - Social media
        # - School website
        # - YouTube
        # - Lunch menu
        # - Calendar
        
        return raw_data
    
    def process_and_store(self, raw_data: Dict[str, Any]):
        """Process raw data and store in Firebase"""
        print("  ⚙️  Processing data...")
        
        processed = self.processor.process(raw_data)
        firebase_client.write_processed_data(processed)
        
        print("  ✅ Data processed and stored")
        
        # Print kid statuses
        for kid_name, kid_data in processed.get('kids', {}).items():
            status = kid_data.get('current_status', 'Unknown')
            location = kid_data.get('location', '')
            print(f"     {kid_name.title()}: {status} ({location})")
    
    def run_once(self):
        """Run pipeline once"""
        try:
            raw_data = self.fetch_all()
            self.process_and_store(raw_data)
        except Exception as e:
            print(f"❌ Pipeline error: {e}")
    
    def run_scheduled(self):
        """Run pipeline on schedule"""
        self.running = True
        
        # Schedule jobs based on config
        sources = self.config['data_sources']
        
        # High-frequency: Weather (10 min)
        if sources.get('weather', {}).get('enabled'):
            schedule.every(10).minutes.do(self.run_once)
        
        # Medium-frequency: Personal schedules (5 min — for status updates)
        schedule.every(5).minutes.do(self._update_schedules_only)
        
        # Run immediately on start
        self.run_once()
        
        print(f"\n🚀 Pipeline running. Press Ctrl+C to stop.\n")
        
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n👋 Stopping pipeline...")
                self.running = False
            except Exception as e:
                print(f"❌ Error: {e}")
                time.sleep(60)  # Wait before retry
    
    def _update_schedules_only(self):
        """Quick update for schedules only (more frequent)"""
        try:
            print(f"\n🔄 Updating schedules at {datetime.now().strftime('%I:%M %p')}")
            raw_data = {
                'personal_schedules': self.fetchers['personal_schedules'].fetch()
            }
            
            # Merge with last weather data if available
            last_weather = firebase_client.get_latest_raw_data('weather', limit=1)
            if last_weather:
                raw_data['weather'] = last_weather[0].get('data', {})
            
            self.process_and_store(raw_data)
            
        except Exception as e:
            print(f"❌ Schedule update error: {e}")

def main():
    """Main entry point"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                    🎓 SchoolINT Pipeline                     ║
║              Family School Dashboard Backend                 ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    pipeline = SchoolINTPipeline()
    pipeline.run_scheduled()

if __name__ == '__main__':
    main()
