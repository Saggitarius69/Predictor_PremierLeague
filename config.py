"""
Configuration module for Premier League Match Prediction Application
Supports multiple environments: development, testing, production
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class with common settings"""
    
    # Application Settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Flask Settings
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16MB
    
    # Model Settings
    MODELS_DIR = os.environ.get('MODELS_DIR', 'models')
    REQUIRED_MODELS = ['Logistic Regression', 'SVM', 'Random Forest']
    MODEL_FILES = {
        'Logistic Regression': ['logistic_regression_model.pkl', 'logistic_model.pkl'],
        'SVM': ['svm_model.pkl'],
        'Random Forest': ['random_forest_model.pkl']
    }
    PREPROCESSOR_FILES = ['preprocessor.pkl']
    
    # Data Settings
    DATA_DIR = os.environ.get('DATA_DIR', 'data')
    SAMPLE_DATA_FILE = os.environ.get('SAMPLE_DATA_FILE', 'enhanced_sample_data.csv')
    
    # Logging Settings
    LOG_DIR = os.environ.get('LOG_DIR', 'logs')
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_MAX_BYTES = int(os.environ.get('LOG_MAX_BYTES', 10 * 1024 * 1024))  # 10MB
    LOG_BACKUP_COUNT = int(os.environ.get('LOG_BACKUP_COUNT', 5))
    LOG_RETENTION_DAYS = int(os.environ.get('LOG_RETENTION_DAYS', 30))
    
    # Performance Settings
    BATCH_SIZE_LIMIT = int(os.environ.get('BATCH_SIZE_LIMIT', 100))
    MEMORY_WARNING_THRESHOLD_MB = int(os.environ.get('MEMORY_WARNING_THRESHOLD_MB', 1000))
    SLOW_REQUEST_THRESHOLD_MS = int(os.environ.get('SLOW_REQUEST_THRESHOLD_MS', 5000))
    
    # Security Settings
    RATE_LIMIT_ENABLED = os.environ.get('RATE_LIMIT_ENABLED', 'False').lower() == 'true'
    RATE_LIMIT_PER_MINUTE = int(os.environ.get('RATE_LIMIT_PER_MINUTE', 60))
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    
    # Feature Settings
    DEFAULT_FEATURE_NAMES = [
        'FTHG', 'FTAG', 'HS', 'AS', 'HST', 'AST', 'HC', 'AC',
        'HF', 'AF', 'HY', 'AY', 'HR', 'AR'
    ]
    
    # Health Check Settings
    HEALTH_CHECK_ENABLED = os.environ.get('HEALTH_CHECK_ENABLED', 'True').lower() == 'true'
    
    @staticmethod
    def init_app(app):
        """Initialize application with configuration"""
        pass


class DevelopmentConfig(Config):
    """Development environment configuration"""
    
    DEBUG = True
    TESTING = False
    
    # Development-specific settings
    LOG_LEVEL = 'DEBUG'
    
    # Flask development server settings
    HOST = '127.0.0.1'
    PORT = 5000
    
    @staticmethod
    def init_app(app):
        Config.init_app(app)
        
        # Development-specific initialization
        print("🔧 Running in DEVELOPMENT mode")
        print(f"🌐 Server will run on http://{DevelopmentConfig.HOST}:{DevelopmentConfig.PORT}")


class TestingConfig(Config):
    """Testing environment configuration"""
    
    DEBUG = False
    TESTING = True
    
    # Testing-specific settings
    LOG_LEVEL = 'WARNING'
    BATCH_SIZE_LIMIT = 10  # Smaller batch size for testing
    
    # Use in-memory or temporary directories for testing
    MODELS_DIR = os.environ.get('TEST_MODELS_DIR', 'test_models')
    LOG_DIR = os.environ.get('TEST_LOG_DIR', 'test_logs')
    
    @staticmethod
    def init_app(app):
        Config.init_app(app)
        
        # Testing-specific initialization
        print("🧪 Running in TESTING mode")


class ProductionConfig(Config):
    """Production environment configuration"""
    
    DEBUG = False
    TESTING = False
    
    # Production-specific settings
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY environment variable must be set in production")
    
    # Security settings
    RATE_LIMIT_ENABLED = True
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '').split(',')
    if not CORS_ORIGINS or CORS_ORIGINS == ['']:
        CORS_ORIGINS = []  # No CORS in production by default
    
    # Performance settings
    LOG_LEVEL = 'INFO'
    MEMORY_WARNING_THRESHOLD_MB = 500  # Lower threshold in production
    
    # Production server settings
    HOST = '0.0.0.0'
    PORT = int(os.environ.get('PORT', 8000))
    WORKERS = int(os.environ.get('WORKERS', 4))
    
    @staticmethod
    def init_app(app):
        Config.init_app(app)
        
        # Production-specific initialization
        print("🚀 Running in PRODUCTION mode")
        print(f"🌐 Server configured for {ProductionConfig.HOST}:{ProductionConfig.PORT}")
        
        # Ensure required directories exist
        os.makedirs(app.config['MODELS_DIR'], exist_ok=True)
        os.makedirs(app.config['LOG_DIR'], exist_ok=True)
        os.makedirs(app.config['DATA_DIR'], exist_ok=True)
        
        # Validate required environment variables
        required_vars = ['SECRET_KEY']
        missing_vars = [var for var in required_vars if not os.environ.get(var)]
        if missing_vars:
            raise ValueError(f"Required environment variables not set: {missing_vars}")


class DockerConfig(ProductionConfig):
    """Docker container configuration"""
    
    # Docker-specific settings
    HOST = '0.0.0.0'
    PORT = int(os.environ.get('PORT', 5000))
    
    # Use container-friendly paths
    MODELS_DIR = '/app/models'
    LOG_DIR = '/app/logs'
    DATA_DIR = '/app/data'
    
    @staticmethod
    def init_app(app):
        ProductionConfig.init_app(app)
        
        print("🐳 Running in DOCKER mode")
        
        # Ensure container directories exist
        for directory in [DockerConfig.MODELS_DIR, DockerConfig.LOG_DIR, DockerConfig.DATA_DIR]:
            os.makedirs(directory, exist_ok=True)


# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'docker': DockerConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    """
    Get configuration class based on environment
    
    Args:
        config_name: Configuration name (development, testing, production, docker)
                    If None, uses FLASK_ENV environment variable
    
    Returns:
        Configuration class
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    return config.get(config_name, DevelopmentConfig)


def validate_config(app):
    """
    Validate application configuration
    
    Args:
        app: Flask application instance
    
    Returns:
        List of validation errors (empty if valid)
    """
    errors = []
    
    # Check required directories
    required_dirs = [
        app.config.get('MODELS_DIR'),
        app.config.get('LOG_DIR'),
        app.config.get('DATA_DIR')
    ]
    
    for directory in required_dirs:
        if directory and not os.path.exists(directory):
            try:
                os.makedirs(directory, exist_ok=True)
            except Exception as e:
                errors.append(f"Cannot create directory {directory}: {e}")
    
    # Check model files exist (in production)
    if not app.config.get('TESTING'):
        models_dir = app.config.get('MODELS_DIR')
        if models_dir and os.path.exists(models_dir):
            model_files = app.config.get('MODEL_FILES', {})
            for model_name, file_list in model_files.items():
                model_found = False
                for filename in file_list:
                    if os.path.exists(os.path.join(models_dir, filename)):
                        model_found = True
                        break
                if not model_found:
                    errors.append(f"Model files not found for {model_name}: {file_list}")
    
    # Check secret key in production
    if app.config.get('ENV') == 'production' and not app.config.get('SECRET_KEY'):
        errors.append("SECRET_KEY must be set in production environment")
    
    return errors