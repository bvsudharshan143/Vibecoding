"""
Configuration Module for Digital Public Asset Framework
Provides configuration classes for different environments
"""

import os
from datetime import timedelta

class Config:
    """
    Base configuration class
    Contains settings common to all environments
    """
    
    # Flask Core Settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'budget_blockchain.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # Set to True for SQL query logging
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False  # Set True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_REFRESH_EACH_REQUEST = True
    
    # Security Settings
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None
    
    # Blockchain Configuration
    BLOCKCHAIN_DIFFICULTY = int(os.environ.get('BLOCKCHAIN_DIFFICULTY', 4))
    BLOCKCHAIN_REWARD = 0  # No mining reward for government system
    
    # Application Settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    
    # Pagination
    TRANSACTIONS_PER_PAGE = 20
    BLOCKS_PER_PAGE = 10
    AUDIT_LOGS_PER_PAGE = 50
    
    # File Upload Settings
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx', 'xls', 'xlsx'}
    
    # Logging Configuration
    LOG_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'logs')
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Cache Configuration
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Rate Limiting
    RATELIMIT_ENABLED = False
    RATELIMIT_STORAGE_URL = 'memory://'
    RATELIMIT_DEFAULT = '100 per hour'
    
    # Transaction Status Options
    TRANSACTION_STATUSES = ['pending', 'approved', 'disbursed', 'completed', 'rejected']
    
    # User Roles
    USER_ROLES = ['admin', 'auditor', 'citizen', 'department_head']
    
    # Email Configuration (Optional)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@budgetchain.gov')
    
    # API Configuration
    API_RATE_LIMIT = '1000 per day'
    API_DOCUMENTATION_ENABLED = True
    
    # Backup Configuration
    BACKUP_ENABLED = True
    BACKUP_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'backups')
    BACKUP_RETENTION_DAYS = 30
    
    @staticmethod
    def init_app(app):
        """
        Initialize application with configuration
        Can be used for additional setup tasks
        """
        # Create necessary directories
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.LOG_FOLDER, exist_ok=True)
        os.makedirs(Config.BACKUP_FOLDER, exist_ok=True)


class DevelopmentConfig(Config):
    """
    Development environment configuration
    """
    DEBUG = True
    TESTING = False
    
    # Less strict security for development
    SESSION_COOKIE_SECURE = False
    
    # More verbose logging
    SQLALCHEMY_ECHO = True
    LOG_LEVEL = 'DEBUG'
    
    # Lower blockchain difficulty for faster testing
    BLOCKCHAIN_DIFFICULTY = 2
    
    # Disable CSRF for easier API testing (not recommended for production)
    WTF_CSRF_ENABLED = False
    
    # Enable API documentation
    API_DOCUMENTATION_ENABLED = True
    
    # Cache disabled for development
    CACHE_TYPE = 'null'
    
    # More permissive rate limiting
    RATELIMIT_DEFAULT = '1000 per hour'
    
    @staticmethod
    def init_app(app):
        Config.init_app(app)
        
        # Additional development setup
        print('=== Development Mode ===')
        print(f'Database: {app.config["SQLALCHEMY_DATABASE_URI"]}')
        print(f'Debug: {app.config["DEBUG"]}')
        print(f'Blockchain Difficulty: {app.config["BLOCKCHAIN_DIFFICULTY"]}')


class ProductionConfig(Config):
    """
    Production environment configuration
    """
    DEBUG = False
    TESTING = False
    
    # Strict security settings
    SESSION_COOKIE_SECURE = True  # Requires HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    # Production database (should use PostgreSQL)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://user:password@localhost/budget_blockchain_prod'
    
    # Strict secret key requirement
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("No SECRET_KEY set for production environment. Set it using environment variable.")
    
    # Production logging
    LOG_LEVEL = 'WARNING'
    SQLALCHEMY_ECHO = False
    
    # Full blockchain difficulty
    BLOCKCHAIN_DIFFICULTY = 4
    
    # Enable CSRF protection
    WTF_CSRF_ENABLED = True
    
    # Redis cache for production
    CACHE_TYPE = os.environ.get('CACHE_TYPE', 'redis')
    CACHE_REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    
    # Rate limiting enabled
    RATELIMIT_ENABLED = True
    RATELIMIT_STORAGE_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/1')
    
    # Disable API documentation in production
    API_DOCUMENTATION_ENABLED = False
    
    # Stricter rate limiting
    RATELIMIT_DEFAULT = '100 per hour'
    API_RATE_LIMIT = '500 per day'
    
    @staticmethod
    def init_app(app):
        Config.init_app(app)
        
        # Production-specific initialization
        import logging
        from logging.handlers import RotatingFileHandler
        
        # Set up file logging
        if not os.path.exists(Config.LOG_FOLDER):
            os.makedirs(Config.LOG_FOLDER)
        
        file_handler = RotatingFileHandler(
            os.path.join(Config.LOG_FOLDER, 'app.log'),
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        
        file_handler.setFormatter(logging.Formatter(Config.LOG_FORMAT))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Digital Public Asset Framework startup')


class TestingConfig(Config):
    """
    Testing environment configuration
    """
    TESTING = True
    DEBUG = True
    
    # Use in-memory SQLite for tests
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # Disable CSRF for testing
    WTF_CSRF_ENABLED = False
    
    # Fast blockchain for testing
    BLOCKCHAIN_DIFFICULTY = 1
    
    # Disable rate limiting for tests
    RATELIMIT_ENABLED = False
    
    # Simple cache for testing
    CACHE_TYPE = 'simple'
    
    # Shorter session lifetime for testing
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=5)
    
    @staticmethod
    def init_app(app):
        Config.init_app(app)
        print('=== Testing Mode ===')


class DockerConfig(ProductionConfig):
    """
    Docker container specific configuration
    """
    # Docker-specific database URL
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:////app/data/budget_blockchain.db'
    
    # Container-specific paths
    UPLOAD_FOLDER = '/app/data/uploads'
    LOG_FOLDER = '/app/data/logs'
    BACKUP_FOLDER = '/app/data/backups'
    
    @staticmethod
    def init_app(app):
        ProductionConfig.init_app(app)
        
        # Create Docker-specific directories
        for folder in [DockerConfig.UPLOAD_FOLDER, 
                      DockerConfig.LOG_FOLDER, 
                      DockerConfig.BACKUP_FOLDER]:
            os.makedirs(folder, exist_ok=True)


# Configuration dictionary for easy access
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'docker': DockerConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    """
    Get configuration class based on environment
    
    Args:
        config_name: Configuration name ('development', 'production', 'testing')
                    If None, uses FLASK_ENV environment variable
    
    Returns:
        Configuration class
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    return config.get(config_name, DevelopmentConfig)


# Export configuration classes and function
__all__ = [
    'Config',
    'DevelopmentConfig',
    'ProductionConfig',
    'TestingConfig',
    'DockerConfig',
    'config',
    'get_config'
]