import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    
    # Packet sniffer config
    NETWORK_INTERFACE = os.getenv('NETWORK_INTERFACE', None)  # Auto-detect if None
    MAX_PACKET_BUFFER = int(os.getenv('MAX_PACKET_BUFFER', 500))
    
    # Database
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'logs', 'sniffer.db')
    
    # Logging
    LOG_FILE = os.path.join(os.path.dirname(__file__), 'logs', 'suspicious_activity.log')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True

# Config selector
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
