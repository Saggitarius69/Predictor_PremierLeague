"""
Logging configuration for Premier League Match Prediction Application
"""

import logging
import logging.handlers
import os
from datetime import datetime


class PredictionLogFilter(logging.Filter):
    """Custom filter for prediction-related logs"""
    
    def filter(self, record):
        # Only allow prediction-related logs
        return hasattr(record, 'prediction_data') or 'prediction' in record.getMessage().lower()


class ErrorLogFormatter(logging.Formatter):
    """Custom formatter for error logs with additional context"""
    
    def format(self, record):
        # Add timestamp and context information
        if hasattr(record, 'request_info'):
            record.request_context = f"\nRequest: {record.request_info.get('method', 'N/A')} {record.request_info.get('url', 'N/A')}\nRemote: {record.request_info.get('remote_addr', 'N/A')}\nUser-Agent: {record.request_info.get('user_agent', 'N/A')}"
        else:
            record.request_context = ""
        
        if hasattr(record, 'traceback_info'):
            record.traceback_context = f"\nTraceback:\n{record.traceback_info}"
        else:
            record.traceback_context = ""
        
        return super().format(record)


def setup_logging(app, log_level=logging.INFO):
    """
    Set up comprehensive logging configuration for the Flask application
    
    Args:
        app: Flask application instance
        log_level: Logging level (default: INFO)
    """
    
    # Create logs directory if it doesn't exist
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"Created logs directory: {log_dir}")
    
    # Clear existing handlers to avoid duplicates
    app.logger.handlers.clear()
    
    # Set logging level
    app.logger.setLevel(log_level)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    error_formatter = ErrorLogFormatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s%(request_context)s%(traceback_context)s\n' + '-' * 80
    )
    
    # Console handler for development
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    app.logger.addHandler(console_handler)
    
    # Main application log file (rotating)
    app_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'app.log'),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    app_handler.setLevel(logging.INFO)
    app_handler.setFormatter(detailed_formatter)
    app.logger.addHandler(app_handler)
    
    # Error log file (rotating) - only errors and critical
    error_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'errors.log'),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=10
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(error_formatter)
    app.logger.addHandler(error_handler)
    
    # Prediction log file (rotating) - for monitoring predictions
    prediction_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'predictions.log'),
        maxBytes=5 * 1024 * 1024,  # 5MB
        backupCount=5
    )
    prediction_handler.setLevel(logging.INFO)
    prediction_handler.setFormatter(logging.Formatter(
        '%(asctime)s - PREDICTION - %(message)s'
    ))
    
    # Create separate prediction logger
    prediction_logger = logging.getLogger('predictions')
    prediction_logger.setLevel(logging.INFO)
    prediction_logger.addHandler(prediction_handler)
    
    # Performance log file - for monitoring response times
    performance_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'performance.log'),
        maxBytes=5 * 1024 * 1024,  # 5MB
        backupCount=3
    )
    performance_handler.setLevel(logging.INFO)
    performance_handler.setFormatter(logging.Formatter(
        '%(asctime)s - PERFORMANCE - %(message)s'
    ))
    
    # Create separate performance logger
    performance_logger = logging.getLogger('performance')
    performance_logger.setLevel(logging.INFO)
    performance_logger.addHandler(performance_handler)
    
    # Security log file - for monitoring security events
    security_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'security.log'),
        maxBytes=5 * 1024 * 1024,  # 5MB
        backupCount=10
    )
    security_handler.setLevel(logging.WARNING)
    security_handler.setFormatter(logging.Formatter(
        '%(asctime)s - SECURITY - %(levelname)s - %(message)s'
    ))
    
    # Create separate security logger
    security_logger = logging.getLogger('security')
    security_logger.setLevel(logging.WARNING)
    security_logger.addHandler(security_handler)
    
    # Suppress some noisy loggers
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    app.logger.info("Logging configuration completed")
    app.logger.info(f"Log files will be stored in: {os.path.abspath(log_dir)}")
    
    return {
        'prediction_logger': prediction_logger,
        'performance_logger': performance_logger,
        'security_logger': security_logger
    }


def log_prediction_event(logger, model_name, prediction, confidence, processing_time=None, 
                        batch_size=None, error=None, remote_addr=None):
    """
    Log prediction events with structured data
    
    Args:
        logger: Prediction logger instance
        model_name: Name of the ML model used
        prediction: Prediction result
        confidence: Prediction confidence score
        processing_time: Time taken for prediction in milliseconds
        batch_size: Size of batch if batch prediction
        error: Error message if prediction failed
        remote_addr: Client IP address
    """
    
    log_data = {
        'model': model_name,
        'prediction': prediction,
        'confidence': confidence,
        'processing_time_ms': processing_time,
        'batch_size': batch_size,
        'remote_addr': remote_addr or 'unknown',
        'timestamp': datetime.now().isoformat()
    }
    
    if error:
        log_data['error'] = str(error)
        logger.error(f"FAILED - {log_data}")
    else:
        logger.info(f"SUCCESS - {log_data}")


def log_performance_event(logger, endpoint, method, processing_time, status_code, 
                         remote_addr=None, user_agent=None):
    """
    Log performance events for monitoring
    
    Args:
        logger: Performance logger instance
        endpoint: API endpoint or route
        method: HTTP method
        processing_time: Time taken in milliseconds
        status_code: HTTP status code
        remote_addr: Client IP address
        user_agent: Client user agent
    """
    
    log_data = {
        'endpoint': endpoint,
        'method': method,
        'processing_time_ms': processing_time,
        'status_code': status_code,
        'remote_addr': remote_addr or 'unknown',
        'user_agent': user_agent or 'unknown',
        'timestamp': datetime.now().isoformat()
    }
    
    logger.info(f"{log_data}")


def log_security_event(logger, event_type, details, remote_addr=None, user_agent=None, 
                      severity='WARNING'):
    """
    Log security-related events
    
    Args:
        logger: Security logger instance
        event_type: Type of security event
        details: Event details
        remote_addr: Client IP address
        user_agent: Client user agent
        severity: Event severity level
    """
    
    log_data = {
        'event_type': event_type,
        'details': details,
        'remote_addr': remote_addr or 'unknown',
        'user_agent': user_agent or 'unknown',
        'timestamp': datetime.now().isoformat()
    }
    
    if severity == 'CRITICAL':
        logger.critical(f"{log_data}")
    elif severity == 'ERROR':
        logger.error(f"{log_data}")
    else:
        logger.warning(f"{log_data}")


def cleanup_old_logs(log_dir='logs', days_to_keep=30):
    """
    Clean up old log files to prevent disk space issues
    
    Args:
        log_dir: Directory containing log files
        days_to_keep: Number of days to keep log files
    """
    
    if not os.path.exists(log_dir):
        return
    
    import time
    current_time = time.time()
    cutoff_time = current_time - (days_to_keep * 24 * 60 * 60)
    
    cleaned_files = []
    for filename in os.listdir(log_dir):
        file_path = os.path.join(log_dir, filename)
        if os.path.isfile(file_path):
            file_time = os.path.getmtime(file_path)
            if file_time < cutoff_time:
                try:
                    os.remove(file_path)
                    cleaned_files.append(filename)
                except OSError:
                    pass  # File might be in use
    
    if cleaned_files:
        print(f"Cleaned up {len(cleaned_files)} old log files: {cleaned_files}")