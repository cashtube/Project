"""
Authentication module for CSPRO
Handles user authentication and authorization
"""

import hashlib
from typing import Optional, Dict
from flask_login import UserMixin
from database import Database

class User(UserMixin):
    """User model for Flask-Login"""
    
    def __init__(self, user_id: int, username: str, role: str):
        self.id = user_id
        self.username = username
        self.role = role
    
    def is_admin(self) -> bool:
        """Check if user is admin"""
        return self.role == 'admin'

class AuthManager:
    """Authentication manager"""
    
    def __init__(self, db: Database):
        self.db = db
        self._init_default_users()
    
    def _init_default_users(self):
        """Initialize default users if they don't exist"""
        default_users = [
            ('admin', 'admin123', 'admin'),
            ('user', 'user123', 'user')
        ]
        
        for username, password, role in default_users:
            if not self.db.get_user(username):
                password_hash = self._hash_password(password)
                self.db.add_user(username, password_hash, role)
    
    @staticmethod
    def _hash_password(password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Authenticate user"""
        user_data = self.db.get_user(username)
        
        if not user_data:
            return None
        
        password_hash = self._hash_password(password)
        
        if user_data['password_hash'] == password_hash:
            return User(
                user_id=user_data['id'],
                username=user_data['username'],
                role=user_data['role']
            )
        
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        # For simplicity, we'll query by ID
        # In production, add a get_user_by_id method to Database
        return None  # Placeholder
    
    def create_user(self, username: str, password: str, role: str = 'user') -> bool:
        """Create a new user"""
        try:
            password_hash = self._hash_password(password)
            self.db.add_user(username, password_hash, role)
            return True
        except Exception:
            return False
