"""
SchoolINT Scheduler
Manages job scheduling for data fetching
"""

import schedule
import time
from datetime import datetime

class Scheduler:
    def __init__(self):
        self.jobs = []
    
    def add_job(self, func, interval, unit='minutes'):
        """Add a scheduled job"""
        if unit == 'minutes':
            job = schedule.every(interval).minutes.do(func)
        elif unit == 'hours':
            job = schedule.every(interval).hours.do(func)
        elif unit == 'days':
            job = schedule.every(interval).days.do(func)
        else:
            raise ValueError(f"Unknown unit: {unit}")
        
        self.jobs.append(job)
        return job
    
    def run(self):
        """Run the scheduler loop"""
        print(f"⏰ Scheduler running with {len(self.jobs)} jobs")
        
        while True:
            schedule.run_pending()
            time.sleep(1)

# For direct testing
if __name__ == '__main__':
    def test_job():
        print(f"Test job ran at {datetime.now()}")
    
    scheduler = Scheduler()
    scheduler.add_job(test_job, 5, 'minutes')
    scheduler.run()
