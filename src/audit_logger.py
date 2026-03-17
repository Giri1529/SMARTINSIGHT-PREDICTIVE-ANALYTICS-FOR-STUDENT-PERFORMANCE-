"""
Audit logging module for Student Performance Prediction System
Tracks administrative actions for compliance and security
"""
import sqlite3
import os
from datetime import datetime
from typing import Dict, List, Optional
from src.config import DATABASE_DIR
from src.exception import CustomException
import sys


# Audit log database path
AUDIT_DB_PATH = os.path.join(DATABASE_DIR, 'audit_logs.db')


def init_audit_db():
    """Initialize audit log database"""
    try:
        os.makedirs(DATABASE_DIR, exist_ok=True)
        conn = sqlite3.connect(AUDIT_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                username TEXT,
                user_role TEXT,
                action_type TEXT NOT NULL,
                action_description TEXT,
                resource_type TEXT,
                resource_id TEXT,
                ip_address TEXT,
                status TEXT DEFAULT 'success',
                error_message TEXT,
                metadata TEXT
            )
        ''')
        
        # Create index for faster queries
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON audit_logs(timestamp DESC)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_user 
            ON audit_logs(username, timestamp DESC)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_action 
            ON audit_logs(action_type, timestamp DESC)
        ''')
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        raise CustomException(e, sys)


def log_action(user_id: Optional[int], username: str, user_role: str,
               action_type: str, action_description: str,
               resource_type: Optional[str] = None,
               resource_id: Optional[str] = None,
               ip_address: Optional[str] = None,
               status: str = 'success',
               error_message: Optional[str] = None,
               metadata: Optional[Dict] = None):
    """
    Log an administrative action
    
    Args:
        user_id: User ID performing the action
        username: Username
        user_role: User role (admin/student)
        action_type: Type of action (e.g., 'bulk_upload', 'report_download', 'model_update')
        action_description: Human-readable description
        resource_type: Type of resource affected (e.g., 'excel_file', 'report', 'model')
        resource_id: Identifier for the resource
        ip_address: IP address of the user
        status: Action status ('success', 'failure', 'warning')
        error_message: Error message if action failed
        metadata: Additional metadata as dictionary
    """
    try:
        init_audit_db()
        
        conn = sqlite3.connect(AUDIT_DB_PATH)
        cursor = conn.cursor()
        
        import json
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor.execute('''
            INSERT INTO audit_logs (
                user_id, username, user_role, action_type, action_description,
                resource_type, resource_id, ip_address, status, error_message, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, username, user_role, action_type, action_description,
            resource_type, resource_id, ip_address, status, error_message, metadata_json
        ))
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error logging audit action: {str(e)}")


def get_audit_logs(limit: int = 100, offset: int = 0,
                   username: Optional[str] = None,
                   action_type: Optional[str] = None,
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None) -> List[Dict]:
    """
    Retrieve audit logs with optional filtering
    
    Args:
        limit: Maximum number of records to return
        offset: Number of records to skip
        username: Filter by username
        action_type: Filter by action type
        start_date: Filter by start date (YYYY-MM-DD)
        end_date: Filter by end date (YYYY-MM-DD)
        
    Returns:
        List of audit log dictionaries
    """
    try:
        init_audit_db()
        
        conn = sqlite3.connect(AUDIT_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = 'SELECT * FROM audit_logs WHERE 1=1'
        params = []
        
        if username:
            query += ' AND username = ?'
            params.append(username)
        
        if action_type:
            query += ' AND action_type = ?'
            params.append(action_type)
        
        if start_date:
            query += ' AND DATE(timestamp) >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND DATE(timestamp) <= ?'
            params.append(end_date)
        
        query += ' ORDER BY timestamp DESC LIMIT ? OFFSET ?'
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        logs = []
        for row in rows:
            log = dict(row)
            # Parse metadata JSON
            if log.get('metadata'):
                import json
                try:
                    log['metadata'] = json.loads(log['metadata'])
                except:
                    log['metadata'] = {}
            logs.append(log)
        
        conn.close()
        return logs
        
    except Exception as e:
        raise CustomException(e, sys)


def get_audit_summary(days: int = 30) -> Dict:
    """
    Get summary statistics for audit logs
    
    Args:
        days: Number of days to include in summary
        
    Returns:
        Dictionary with summary statistics
    """
    try:
        init_audit_db()
        
        conn = sqlite3.connect(AUDIT_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Total actions in period
        cursor.execute('''
            SELECT COUNT(*) as total
            FROM audit_logs
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
        ''', (days,))
        total = cursor.fetchone()['total']
        
        # Actions by type
        cursor.execute('''
            SELECT action_type, COUNT(*) as count
            FROM audit_logs
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY action_type
            ORDER BY count DESC
        ''', (days,))
        actions_by_type = {row['action_type']: row['count'] for row in cursor.fetchall()}
        
        # Actions by user
        cursor.execute('''
            SELECT username, user_role, COUNT(*) as count
            FROM audit_logs
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY username, user_role
            ORDER BY count DESC
            LIMIT 10
        ''', (days,))
        top_users = [dict(row) for row in cursor.fetchall()]
        
        # Failed actions
        cursor.execute('''
            SELECT COUNT(*) as failed
            FROM audit_logs
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
            AND status = 'failure'
        ''', (days,))
        failed = cursor.fetchone()['failed']
        
        conn.close()
        
        return {
            'total_actions': total,
            'actions_by_type': actions_by_type,
            'top_users': top_users,
            'failed_actions': failed,
            'period_days': days
        }
        
    except Exception as e:
        raise CustomException(e, sys)


# Action type constants for consistency
class AuditActions:
    BULK_UPLOAD = 'bulk_upload'
    REPORT_DOWNLOAD = 'report_download'
    PREDICTION_MADE = 'prediction_made'
    MODEL_UPDATE = 'model_update'
    USER_LOGIN = 'user_login'
    USER_LOGOUT = 'user_logout'
    USER_REGISTER = 'user_register'
    SETTINGS_CHANGE = 'settings_change'
    DATA_EXPORT = 'data_export'
    DATA_DELETE = 'data_delete'


if __name__ == '__main__':
    # Test audit logging
    print("Testing audit logging system...")
    
    # Initialize database
    init_audit_db()
    print("[OK] Audit database initialized")
    
    # Log a test action
    log_action(
        user_id=1,
        username='admin',
        user_role='admin',
        action_type=AuditActions.BULK_UPLOAD,
        action_description='Uploaded student data file for CS department',
        resource_type='excel_file',
        resource_id='test_upload_123.xlsx',
        metadata={'students': 50, 'department': 'CS'}
    )
    print("[OK] Test action logged")
    
    # Retrieve logs
    logs = get_audit_logs(limit=10)
    print(f"[OK] Retrieved {len(logs)} audit logs")
    
    # Get summary
    summary = get_audit_summary(days=30)
    print(f"[OK] Audit summary: {summary['total_actions']} actions in last 30 days")
    
    print("\n✓ Audit logging system ready")
