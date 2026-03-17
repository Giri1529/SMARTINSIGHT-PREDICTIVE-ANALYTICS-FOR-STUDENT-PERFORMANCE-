"""
Authentication module for Student Performance Prediction System
Handles user authentication, session management, and password security
"""
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from src.config import DATABASE_DIR
from src.exception import CustomException
import sys


# User database path
USER_DB_PATH = os.path.join(DATABASE_DIR, 'users.db')


class User(UserMixin):
    """User model for Flask-Login"""
    
    def __init__(self, id, username, role='admin'):
        self.id = id
        self.username = username
        self.role = role
    
    def __repr__(self):
        return f'<User {self.username}>'


def init_user_db():
    """Initialize user database"""
    try:
        os.makedirs(DATABASE_DIR, exist_ok=True)
        conn = sqlite3.connect(USER_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'admin',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        raise CustomException(e, sys)


def create_user(username: str, password: str, role: str = 'student') -> bool:
    """
    Create a new user
    
    Args:
        username: Username
        password: Plain text password
        role: User role (admin, student)
        
    Returns:
        True if user created successfully
    """
    try:
        init_user_db()
        
        password_hash = generate_password_hash(password)
        
        conn = sqlite3.connect(USER_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            'INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
            (username, password_hash, role)
        )
        
        conn.commit()
        conn.close()
        
        return True
        
    except sqlite3.IntegrityError:
        print(f"User {username} already exists")
        return False
    except Exception as e:
        raise CustomException(e, sys)


def register_user(username: str, password: str, role: str = 'student') -> tuple:
    """
    Register a new user with validation
    
    Args:
        username: Username (min 3 characters)
        password: Password (min 6 characters)
        role: User role
        
    Returns:
        (success: bool, message: str)
    """
    try:
        # Validation
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        
        if role not in ['admin', 'student']:
            return False, "Invalid role"
        
        # Create user
        success = create_user(username, password, role)
        
        if success:
            return True, "Account created successfully!"
        else:
            return False, "Username already exists"
            
    except Exception as e:
        return False, f"Error: {str(e)}"


def verify_user(username: str, password: str) -> User:
    """
    Verify user credentials
    
    Args:
        username: Username
        password: Plain text password
        
    Returns:
        User object if credentials valid, None otherwise
    """
    try:
        init_user_db()
        
        conn = sqlite3.connect(USER_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT * FROM users WHERE username = ?',
            (username,)
        )
        
        user_row = cursor.fetchone()
        conn.close()
        
        if user_row and check_password_hash(user_row['password_hash'], password):
            return User(
                id=user_row['id'],
                username=user_row['username'],
                role=user_row['role']
            )
        
        return None
        
    except Exception as e:
        raise CustomException(e, sys)


def get_user_by_id(user_id: int) -> User:
    """
    Get user by ID (for Flask-Login)
    
    Args:
        user_id: User ID
        
    Returns:
        User object or None
    """
    try:
        init_user_db()
        
        conn = sqlite3.connect(USER_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT * FROM users WHERE id = ?',
            (user_id,)
        )
        
        user_row = cursor.fetchone()
        conn.close()
        
        if user_row:
            return User(
                id=user_row['id'],
                username=user_row['username'],
                role=user_row['role']
            )
        
        return None
        
    except Exception as e:
        raise CustomException(e, sys)


def change_password(username: str, old_password: str, new_password: str) -> bool:
    """
    Change user password
    
    Args:
        username: Username
        old_password: Current password
        new_password: New password
        
    Returns:
        True if password changed successfully
    """
    try:
        # Verify old password
        user = verify_user(username, old_password)
        if not user:
            return False
        
        # Update password
        new_hash = generate_password_hash(new_password)
        
        conn = sqlite3.connect(USER_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            'UPDATE users SET password_hash = ? WHERE username = ?',
            (new_hash, username)
        )
        
        conn.commit()
        conn.close()
        
        return True
        
    except Exception as e:
        raise CustomException(e, sys)


def list_users():
    """List all users (for admin purposes)"""
    try:
        init_user_db()
        
        conn = sqlite3.connect(USER_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username, role, created_at FROM users')
        users = cursor.fetchall()
        conn.close()
        
        return [dict(user) for user in users]
        
    except Exception as e:
        raise CustomException(e, sys)


# Initialize database and create default admin user
def setup_default_admin():
    """Create default admin user if no users exist"""
    try:
        init_user_db()
        
        conn = sqlite3.connect(USER_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM users')
        count = cursor.fetchone()[0]
        conn.close()
        
        if count == 0:
            # Create default admin
            create_user('admin', 'admin123', 'admin')
            print("[INFO] Default admin user created (username: admin, password: admin123)")
            print("[WARNING] Please change the default password after first login!")
            
    except Exception as e:
        print(f"Error setting up default admin: {str(e)}")


if __name__ == '__main__':
    # Setup and test
    setup_default_admin()
    print("User authentication system initialized")
    
    # List users
    users = list_users()
    print(f"\nTotal users: {len(users)}")
    for user in users:
        print(f"  - {user['username']} ({user['role']})")
