"""
Social Media Fetcher (X/Twitter)
Fetches posts from school accounts
"""

import os
from typing import Dict, Any, List
from dotenv import load_dotenv

load_dotenv()

class SocialMediaFetcher:
    def __init__(self):
        self.api_key = os.getenv('X_API_KEY')
        self.api_secret = os.getenv('X_API_SECRET')
        self.access_token = os.getenv('X_ACCESS_TOKEN')
        self.access_secret = os.getenv('X_ACCESS_SECRET')
        
        self.accounts = ['@ElmCreekElem', '@ISD279']
    
    def fetch(self) -> Dict[str, Any]:
        """Fetch recent posts from school accounts"""
        if not self.api_key:
            print("⚠️  No X API credentials found — using mock data")
            return self._get_mock_data()
        
        try:
            import tweepy
            
            # Authenticate
            auth = tweepy.OAuthHandler(self.api_key, self.api_secret)
            auth.set_access_token(self.access_token, self.access_secret)
            api = tweepy.API(auth)
            
            posts = []
            for account in self.accounts:
                try:
                    # Get recent tweets
                    tweets = api.user_timeline(screen_name=account, count=5, tweet_mode='extended')
                    for tweet in tweets:
                        posts.append({
                            'account': account,
                            'text': tweet.full_text,
                            'created_at': tweet.created_at.isoformat(),
                            'url': f"https://twitter.com/{account}/status/{tweet.id}"
                        })
                except Exception as e:
                    print(f"Error fetching {account}: {e}")
            
            return {
                'timestamp': datetime.now().isoformat(),
                'posts': posts
            }
            
        except Exception as e:
            print(f"❌ Social media fetch error: {e}")
            return self._get_mock_data()
    
    def _get_mock_data(self) -> Dict[str, Any]:
        """Return mock social data"""
        return {
            'timestamp': datetime.now().isoformat(),
            'posts': [
                {
                    'account': '@ElmCreekElem',
                    'text': '🎉 Great job to all students on the science fair!',
                    'created_at': '2026-02-04T10:00:00',
                    'url': 'https://twitter.com/ElmCreekElem/status/123456'
                },
                {
                    'account': '@ISD279',
                    'text': 'Reminder: No school next Monday for teacher in-service.',
                    'created_at': '2026-02-03T14:30:00',
                    'url': 'https://twitter.com/ISD279/status/789012'
                }
            ]
        }

# For direct testing
if __name__ == '__main__':
    from datetime import datetime
    fetcher = SocialMediaFetcher()
    data = fetcher.fetch()
    print(data)
