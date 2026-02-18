import sqlite3
import os
from datetime import datetime
import pickle

class DatabaseManager:
    def __init__(self, db_path='device/attendance.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table - stores user metadata and path to face encoding
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                face_encoding_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Attendance table - stores attendance logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date TEXT NOT NULL,
                synced INTEGER DEFAULT 0,
                device_id TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Latency logs table - stores performance metrics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS latency_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inference_type TEXT NOT NULL,
                duration_ms REAL NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # User operations
    def add_user(self, name, email, face_encoding_path):
        """Add a new user to the database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (name, email, face_encoding_path) VALUES (?, ?, ?)',
                (name, email, face_encoding_path)
            )
            conn.commit()
            user_id = cursor.lastrowid
            return user_id
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_user(self, user_id):
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    def get_all_users(self):
        """Get all users"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, email, created_at FROM users')
        users = cursor.fetchall()
        conn.close()
        return users
    
    def get_user_by_email(self, email):
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    # Attendance operations
    def mark_attendance(self, user_id, device_id='edge_device_001'):
        """Mark attendance for a user (only once per day)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Check if already marked today
        cursor.execute(
            'SELECT id FROM attendance WHERE user_id = ? AND date = ?',
            (user_id, today)
        )
        
        if cursor.fetchone():
            conn.close()
            return False  # Already marked
        
        # Mark attendance
        cursor.execute(
            'INSERT INTO attendance (user_id, date, device_id) VALUES (?, ?, ?)',
            (user_id, today, device_id)
        )
        conn.commit()
        conn.close()
        return True
    
    def get_attendance_records(self, limit=100):
        """Get recent attendance records"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.id, u.name, u.email, a.timestamp, a.date, a.synced
            FROM attendance a
            JOIN users u ON a.user_id = u.id
            ORDER BY a.timestamp DESC
            LIMIT ?
        ''', (limit,))
        records = cursor.fetchall()
        conn.close()
        return records
    
    def get_unsynced_attendance(self):
        """Get attendance records that haven't been synced to cloud"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.id, a.user_id, a.timestamp, a.date, a.device_id
            FROM attendance a
            WHERE a.synced = 0
        ''')
        records = cursor.fetchall()
        conn.close()
        return records
    
    def mark_attendance_synced(self, attendance_ids):
        """Mark attendance records as synced"""
        conn = self.get_connection()
        cursor = conn.cursor()
        placeholders = ','.join('?' * len(attendance_ids))
        cursor.execute(
            f'UPDATE attendance SET synced = 1 WHERE id IN ({placeholders})',
            attendance_ids
        )
        conn.commit()
        conn.close()
    
    def get_today_attendance_count(self):
        """Get count of attendance marked today"""
        conn = self.get_connection()
        cursor = conn.cursor()
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('SELECT COUNT(*) FROM attendance WHERE date = ?', (today,))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    # Latency logging
    def log_latency(self, inference_type, duration_ms):
        """Log latency measurement"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO latency_logs (inference_type, duration_ms) VALUES (?, ?)',
            (inference_type, duration_ms)
        )
        conn.commit()
        conn.close()
    
    def get_latency_stats(self, limit=100):
        """Get latency statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT inference_type, duration_ms, timestamp
            FROM latency_logs
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        logs = cursor.fetchall()
        conn.close()
        return logs
