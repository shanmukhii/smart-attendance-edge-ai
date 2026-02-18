"""
Background Sync Service
Periodically syncs attendance logs to Supabase cloud
PRIVACY: Only syncs attendance metadata (user_id, timestamp) - NO face encodings
"""

import threading
import time
import os
from datetime import datetime
from dotenv import load_dotenv

from device.utils.db_manager import DatabaseManager
from cloud.cloud_api import cloud_api

load_dotenv()


class SyncService:
    def __init__(self):
        self.db = DatabaseManager()
        self.sync_interval = int(os.getenv('SYNC_INTERVAL', 300))  # Default: 5 minutes
        self.running = False
        self.thread = None
        self.last_sync_time = None
        self.last_sync_status = None
        self.total_synced = 0
        self.total_failed = 0
    
    def start(self):
        """Start the background sync service"""
        if self.running:
            print("Sync service already running")
            return
        
        if not cloud_api.enabled:
            print("Cloud sync disabled - Supabase not configured")
            print("Attendance logs will be stored locally only")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._sync_loop, daemon=True)
        self.thread.start()
        print(f"Sync service started (interval: {self.sync_interval}s)")
    
    def stop(self):
        """Stop the background sync service"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("Sync service stopped")
    
    def _sync_loop(self):
        """Main sync loop - runs in background thread"""
        while self.running:
            try:
                self.sync_now()
            except Exception as e:
                print(f"Sync error: {e}")
                self.last_sync_status = 'error'
            
            # Wait for next sync interval
            time.sleep(self.sync_interval)
    
    def sync_now(self):
        """
        Perform sync immediately
        Syncs only unsynced attendance records (ID + timestamp)
        """
        # Get unsynced records from local database
        unsynced = self.db.get_unsynced_attendance()
        
        if not unsynced:
            self.last_sync_status = 'up_to_date'
            self.last_sync_time = datetime.now()
            return {
                'success': True,
                'message': 'No records to sync',
                'synced_count': 0
            }
        
        print(f"Syncing {len(unsynced)} attendance records to cloud...")
        
        # Sync to Supabase (ONLY metadata, NO face data)
        result = cloud_api.sync_attendance_records(unsynced)
        
        # Mark successfully synced records in local database
        if result['synced_ids']:
            self.db.mark_attendance_synced(result['synced_ids'])
            self.total_synced += result['synced_count']
        
        self.total_failed += result['failed_count']
        self.last_sync_time = datetime.now()
        self.last_sync_status = 'success' if result['success'] else 'partial'
        
        print(f"Sync complete: {result['synced_count']} synced, {result['failed_count']} failed")
        
        return result
    
    def get_status(self):
        """Get current sync service status"""
        return {
            'enabled': cloud_api.enabled,
            'running': self.running,
            'last_sync_time': self.last_sync_time.isoformat() if self.last_sync_time else None,
            'last_sync_status': self.last_sync_status,
            'sync_interval': self.sync_interval,
            'total_synced': self.total_synced,
            'total_failed': self.total_failed,
            'pending_sync': len(self.db.get_unsynced_attendance())
        }


# Global sync service instance
sync_service = SyncService()
