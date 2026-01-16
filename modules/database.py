"""
Database Module
Handles SQLite database operations for suspicious activity logging
"""

import sqlite3
from datetime import datetime
import logging
import os

logger = logging.getLogger(__name__)

class Database:
    """SQLite database handler"""
    
    def __init__(self, db_path):
        """Initialize database"""
        self.db_path = db_path
        self.init_db()
        
    def init_db(self):
        """Initialize database tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create suspicious activities table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS suspicious_activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    threat_type TEXT NOT NULL,
                    message TEXT NOT NULL,
                    source_ip TEXT NOT NULL
                )
            ''')
            
            # Create packets table for logging
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS packet_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    src_ip TEXT,
                    dst_ip TEXT,
                    protocol TEXT,
                    port INTEGER,
                    info TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info(f"Database initialized: {self.db_path}")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            
    def insert_suspicious_activity(self, threat_type, message, source_ip):
        """Insert suspicious activity"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO suspicious_activities (timestamp, threat_type, message, source_ip)
                VALUES (?, ?, ?, ?)
            ''', (datetime.now().isoformat(), threat_type, message, source_ip))
            
            conn.commit()
            conn.close()
            logger.info(f"Logged suspicious activity: {threat_type}")
        except Exception as e:
            logger.error(f"Error inserting suspicious activity: {e}")
            
    def insert_packet(self, src_ip, dst_ip, protocol, port, info):
        """Insert packet log"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO packet_log (timestamp, src_ip, dst_ip, protocol, port, info)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (datetime.now().isoformat(), src_ip, dst_ip, protocol, port, info))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error inserting packet: {e}")
            
    def get_suspicious_activities(self, limit=100):
        """Get recent suspicious activities"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM suspicious_activities
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            
            return results
        except Exception as e:
            logger.error(f"Error retrieving suspicious activities: {e}")
            return []
            
    def get_packet_logs(self, limit=100):
        """Get recent packet logs"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM packet_log
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            
            return results
        except Exception as e:
            logger.error(f"Error retrieving packet logs: {e}")
            return []
            
    def clear_old_activities(self, days=7):
        """Clear activities older than N days"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Calculate date threshold
            from datetime import datetime, timedelta
            threshold = (datetime.now() - timedelta(days=days)).isoformat()
            
            cursor.execute('''
                DELETE FROM suspicious_activities
                WHERE timestamp < ?
            ''', (threshold,))
            
            conn.commit()
            conn.close()
            logger.info(f"Cleared activities older than {days} days")
        except Exception as e:
            logger.error(f"Error clearing old activities: {e}")
