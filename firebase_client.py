"""
Firebase Firestore Client
Handles all database operations for SchoolINT
"""

import os
import json
import hashlib
from datetime import datetime
from typing import Dict, Any, Optional

# Firebase imports
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("⚠️  firebase-admin not installed. Running in mock mode.")

from dotenv import load_dotenv

load_dotenv()

class FirebaseClient:
    def __init__(self):
        self.db = None
        self.mock_mode = not FIREBASE_AVAILABLE
        self.mock_data = {
            'raw_data': [],
            'processed_data': [],
            'config': {}
        }
        
        if not self.mock_mode:
            self._initialize_firebase()
    
    def _initialize_firebase(self):
        """Initialize Firebase connection"""
        try:
            cred_path = os.getenv('FIREBASE_CREDENTIALS_PATH', './firebase-credentials.json')
            
            if not os.path.exists(cred_path):
                print(f"⚠️  Firebase credentials not found at {cred_path}")
                print("Running in mock mode — data will not persist")
                self.mock_mode = True
                return
            
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            self.db = firestore.client()
            print("✅ Firebase connected successfully")
            
        except Exception as e:
            print(f"⚠️  Firebase initialization error: {e}")
            print("Running in mock mode")
            self.mock_mode = True
    
    def compute_hash(self, data: Dict[str, Any]) -> str:
        """Compute hash of data to check for changes"""
        data_str = json.dumps(data, sort_keys=True, default=str)
        return hashlib.md5(data_str.encode()).hexdigest()
    
    def write_raw_data(self, source: str, data: Dict[str, Any]) -> bool:
        """Write raw fetched data to Firestore (only if changed)"""
        try:
            timestamp = datetime.now().isoformat()
            data_hash = self.compute_hash(data)
            
            doc_data = {
                'timestamp': timestamp,
                'source': source,
                'data': data,
                'hash': data_hash
            }
            
            if self.mock_mode:
                # Check if data changed
                if self.mock_data['raw_data']:
                    last_entry = self.mock_data['raw_data'][-1]
                    if last_entry.get('source') == source and last_entry.get('hash') == data_hash:
                        return False  # No change
                
                self.mock_data['raw_data'].append(doc_data)
                print(f"📝 Mock: Raw data written for {source}")
                return True
            
            # Check if data changed (compare with last entry for this source)
            last_doc = self.db.collection('raw_data').where('source', '==', source).order_by('timestamp', direction=firestore.Query.DESCENDING).limit(1).get()
            
            if last_doc and last_doc[0].to_dict().get('hash') == data_hash:
                return False  # Data hasn't changed
            
            # Write new data
            self.db.collection('raw_data').add(doc_data)
            print(f"📝 Raw data written for {source}")
            return True
            
        except Exception as e:
            print(f"❌ Error writing raw data: {e}")
            return False
    
    def write_processed_data(self, data: Dict[str, Any]) -> bool:
        """Write processed data to Firestore"""
        try:
            timestamp = datetime.now().isoformat()
            data_hash = self.compute_hash(data)
            
            doc_data = {
                'timestamp': timestamp,
                'data': data,
                'hash': data_hash
            }
            
            if self.mock_mode:
                self.mock_data['processed_data'].append(doc_data)
                print("📝 Mock: Processed data written")
                return True
            
            self.db.collection('processed_data').add(doc_data)
            print("📝 Processed data written")
            return True
            
        except Exception as e:
            print(f"❌ Error writing processed data: {e}")
            return False
    
    def get_latest_raw_data(self, source: Optional[str] = None, limit: int = 1) -> list:
        """Get latest raw data (optionally filtered by source)"""
        try:
            if self.mock_mode:
                data = self.mock_data['raw_data']
                if source:
                    data = [d for d in data if d.get('source') == source]
                return sorted(data, key=lambda x: x.get('timestamp', ''), reverse=True)[:limit]
            
            query = self.db.collection('raw_data')
            if source:
                query = query.where('source', '==', source)
            
            docs = query.order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit).get()
            return [doc.to_dict() for doc in docs]
            
        except Exception as e:
            print(f"❌ Error fetching raw data: {e}")
            return []
    
    def get_latest_processed_data(self, limit: int = 1) -> list:
        """Get latest processed data"""
        try:
            if self.mock_mode:
                return sorted(self.mock_data['processed_data'], 
                            key=lambda x: x.get('timestamp', ''), 
                            reverse=True)[:limit]
            
            docs = self.db.collection('processed_data').order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit).get()
            return [doc.to_dict() for doc in docs]
            
        except Exception as e:
            print(f"❌ Error fetching processed data: {e}")
            return []
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration from Firestore"""
        try:
            if self.mock_mode:
                return self.mock_data['config']
            
            doc = self.db.collection('config').document('current').get()
            if doc.exists:
                return doc.to_dict()
            return {}
            
        except Exception as e:
            print(f"❌ Error fetching config: {e}")
            return {}
    
    def update_config(self, config: Dict[str, Any]) -> bool:
        """Update configuration in Firestore"""
        try:
            if self.mock_mode:
                self.mock_data['config'] = config
                print("📝 Mock: Config updated")
                return True
            
            self.db.collection('config').document('current').set(config)
            print("📝 Config updated")
            return True
            
        except Exception as e:
            print(f"❌ Error updating config: {e}")
            return False

# Global client instance
firebase_client = FirebaseClient()
