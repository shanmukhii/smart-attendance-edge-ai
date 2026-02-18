from device.utils.db_manager import DatabaseManager
from datetime import datetime
import os

class AttendanceManager:
    def __init__(self):
        self.db = DatabaseManager()
        self.device_id = os.getenv('DEVICE_ID', 'edge_device_001')
    
    def mark_attendance(self, user_id):
        """
        Mark attendance for a user (only once per day)
        Returns: True if marked, False if already marked today
        """
        return self.db.mark_attendance(user_id, self.device_id)
    
    def get_recent_attendance(self, limit=100):
        """Get recent attendance records"""
        records = self.db.get_attendance_records(limit)
        
        # Format records for display
        formatted = []
        for record in records:
            formatted.append({
                'id': record[0],
                'name': record[1],
                'email': record[2],
                'timestamp': record[3],
                'date': record[4],
                'synced': bool(record[5])
            })
        
        return formatted
    
    def get_today_count(self):
        """Get count of attendance marked today"""
        return self.db.get_today_attendance_count()
    
    def get_unsynced_records(self):
        """Get attendance records that need to be synced"""
        return self.db.get_unsynced_attendance()
    
    def mark_synced(self, attendance_ids):
        """Mark records as synced to cloud"""
        self.db.mark_attendance_synced(attendance_ids)

# Global attendance manager
attendance_manager = AttendanceManager()
