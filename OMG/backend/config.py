# CSPRO Configuration
# Central configuration file for easy customization

import os
from datetime import timedelta

class Config:
    """Application configuration"""
    
    # Flask Settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'cspro-secret-key-change-in-production'
    DEBUG = True
    
    # Session Settings
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = False  # Set True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)
    
    # Upload Settings
    UPLOAD_FOLDER = 'uploads'
    PCAP_FOLDER = 'pcap_files'
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size
    ALLOWED_EXTENSIONS = {'.pcap', '.pcapng', '.cap'}
    
    # Database Settings (SQLite for simplicity)
    DATABASE_PATH = 'cspro.db'
    
    # Analysis Settings
    MAX_PACKETS_TO_DISPLAY = 100
    MAX_CONVERSATIONS = 20
    MAX_STATISTICS_ITEMS = 10
    
    # Capture Settings
    DEFAULT_PACKET_COUNT = 100
    MAX_PACKET_COUNT = 10000
    
    # CORS Settings
    CORS_ORIGINS = "*"
    CORS_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    CORS_HEADERS = ["Content-Type", "Authorization"]

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True

# Default configuration
config = DevelopmentConfig()
