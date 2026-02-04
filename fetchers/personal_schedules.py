"""
Personal Schedules Fetcher
Calculates dynamic status for Brady and Lydia based on current time
All times in Central Time (CST), 12-hour format
"""

import json
from datetime import datetime
from typing import Dict, Any
import pytz

class PersonalScheduleFetcher:
    def __init__(self, config_path: str = 'config.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.timezone = pytz.timezone(self.config['family']['timezone'])
    
    def fetch(self) -> Dict[str, Any]:
        """Fetch current status for all kids"""
        now = datetime.now(self.timezone)
        
        return {
            'timestamp': now.isoformat(),
            'kids': {
                'brady': self._get_brady_status(now),
                'lydia': self._get_lydia_status(now)
            }
        }
    
    def _get_brady_status(self, now: datetime) -> Dict[str, Any]:
        """Calculate Brady's current status"""
        brady = self.config['kids']['brady']
        schedule = brady['schedule']
        times = schedule['times']
        
        # Parse times
        bus_pickup = self._parse_time(times['bus_pickup'])
        school_start = self._parse_time(times['school_start'])
        lunch_start = self._parse_time(times['lunch_start'])
        lunch_end = self._parse_time(times['lunch_end'])
        recess_start = self._parse_time(times['recess_start'])
        recess_end = self._parse_time(times['recess_end'])
        school_end = self._parse_time(times['school_end'])
        bus_dropoff = self._parse_time(times['bus_dropoff'])
        
        current_time = now.time()
        day_name = now.strftime('%A')
        
        # Check if school day
        is_school_day = day_name in schedule['days']
        
        if not is_school_day:
            return {
                'name': brady['name'],
                'current_status': 'DAY OFF',
                'location': 'Home',
                'next_event': f"School on {self._next_school_day(schedule['days'])}",
                'schedule': schedule
            }
        
        # Determine current status
        status = 'NOT IN SESSION'
        location = 'Home'
        
        if bus_pickup <= current_time < school_start:
            status = 'BUS IN ROUTE'
            location = 'School Bus'
        elif school_start <= current_time < lunch_start:
            status = 'IN SESSION'
            location = 'Elm Creek Elementary'
        elif lunch_start <= current_time < lunch_end:
            status = 'LUNCH'
            location = 'Elm Creek Elementary - Cafeteria'
        elif recess_start <= current_time < recess_end:
            status = 'RECESS'
            location = 'Elm Creek Elementary - Playground'
        elif recess_end <= current_time < school_end:
            status = 'IN SESSION'
            location = 'Elm Creek Elementary'
        elif school_end <= current_time < bus_dropoff:
            status = 'BUS IN ROUTE'
            location = 'School Bus'
        elif current_time >= bus_dropoff:
            status = 'HOME'
            location = 'Home'
        
        # Check extracurriculars
        extracurricular = self._check_extracurricular(brady.get('extracurriculars', []), now)
        
        return {
            'name': brady['name'],
            'grade': brady['grade'],
            'teacher': brady.get('teacher'),
            'current_status': status,
            'location': location,
            'time': now.strftime('%I:%M %p'),
            'day': day_name,
            'extracurricular_now': extracurricular,
            'next_event': self._get_next_event(current_time, times, extracurricular),
            'today_schedule': {
                'bus_pickup': times['bus_pickup'],
                'school_start': times['school_start'],
                'lunch': f"{times['lunch_start']} - {times['lunch_end']}",
                'recess': f"{times['recess_start']} - {times['recess_end']}",
                'school_end': times['school_end'],
                'bus_dropoff': times['bus_dropoff']
            }
        }
    
    def _get_lydia_status(self, now: datetime) -> Dict[str, Any]:
        """Calculate Lydia's current status"""
        lydia = self.config['kids']['lydia']
        schedule = lydia['schedule']
        
        day_name = now.strftime('%A')
        current_time = now.time()
        
        # Check care schedule
        if day_name in schedule['days']:  # M/W/F = KinderCare
            status = 'AT KINDERCARE'
            location = 'KinderCare Champlin'
            
            # Check if during dropoff/pickup hours
            dropoff = self._parse_time(schedule['times']['dropoff'])
            pickup = self._parse_time(schedule['times']['pickup'])
            
            if current_time < dropoff:
                status = 'HOME'
                location = 'Home'
            elif current_time >= pickup:
                status = 'HOME'
                location = 'Home'
                
        elif day_name == 'Tuesday':
            status = 'WITH GRANDMA'
            location = 'Grandma Vicki'
        elif day_name == 'Thursday':
            status = 'WITH GRANDMA'
            location = 'Grandma Mary'
        else:
            status = 'HOME'
            location = 'Home'
        
        # Check extracurricular
        extracurricular = self._check_extracurricular(lydia.get('extracurriculars', []), now)
        
        return {
            'name': lydia['name'],
            'grade': lydia['grade'],
            'current_status': status,
            'location': location,
            'time': now.strftime('%I:%M %p'),
            'day': day_name,
            'extracurricular_now': extracurricular,
            'schedule': schedule['days']
        }
    
    def _parse_time(self, time_str: str) -> datetime.time:
        """Parse 12-hour time string to time object"""
        try:
            return datetime.strptime(time_str.strip(), '%I:%M %p').time()
        except ValueError:
            try:
                return datetime.strptime(time_str.strip(), '%H:%M').time()
            except ValueError:
                # Return midnight as fallback
                return datetime.min.time()
    
    def _next_school_day(self, school_days: list) -> str:
        """Find the next school day"""
        now = datetime.now(self.timezone)
        days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        current_idx = days_of_week.index(now.strftime('%A'))
        
        for i in range(1, 8):  # Check next 7 days
            next_idx = (current_idx + i) % 7
            if days_of_week[next_idx] in school_days:
                return days_of_week[next_idx]
        
        return 'Unknown'
    
    def _check_extracurricular(self, activities: list, now: datetime) -> Dict[str, Any]:
        """Check if currently in extracurricular activity"""
        day_name = now.strftime('%A')
        current_time = now.time()
        
        for activity in activities:
            if activity['day'] == day_name:
                # Parse activity time
                time_range = activity['time']
                start_str, end_str = time_range.split('-')
                
                start_time = self._parse_time(start_str.strip())
                end_time = self._parse_time(end_str.strip())
                
                if start_time <= current_time <= end_time:
                    return {
                        'active': True,
                        'activity': activity['activity'],
                        'location': activity.get('location', ''),
                        'ends_at': end_str.strip()
                    }
        
        return {'active': False}
    
    def _get_next_event(self, current_time, times: dict, extracurricular: dict) -> str:
        """Determine what's happening next"""
        events = [
            ('bus_pickup', 'Bus Pickup'),
            ('school_start', 'School Starts'),
            ('lunch_start', 'Lunch'),
            ('recess_start', 'Recess'),
            ('recess_end', 'Back to Class'),
            ('school_end', 'School Ends'),
            ('bus_dropoff', 'Bus Dropoff')
        ]
        
        for key, label in events:
            event_time = self._parse_time(times[key])
            if current_time < event_time:
                return f"{label} at {times[key]}"
        
        if extracurricular.get('active'):
            return f"{extracurricular['activity']} until {extracurricular['ends_at']}"
        
        return 'Done for the day'

# For direct testing
if __name__ == '__main__':
    fetcher = PersonalScheduleFetcher()
    data = fetcher.fetch()
    print(json.dumps(data, indent=2))
