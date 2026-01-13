"""
Flask Web Application for Premier League Match Prediction
"""

from flask import Flask, render_template, request, jsonify
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
import os
import sys
import logging
import traceback
from functools import wraps

# Import configuration and logging
from config import get_config, validate_config
from logging_config import (
    setup_logging, 
    log_prediction_event, 
    log_performance_event, 
    log_security_event,
    cleanup_old_logs
)

# Add utils directory to path for imports
sys.path.append('utils')

# Create Flask app with configuration
def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    config_class = get_config(config_name)
    app.config.from_object(config_class)
    
    # Initialize configuration
    config_class.init_app(app)
    
    # Validate configuration
    config_errors = validate_config(app)
    if config_errors:
        for error in config_errors:
            print(f"Configuration Error: {error}")
        if not app.config.get('TESTING'):
            sys.exit(1)
    
    return app

# Create app instance
app = create_app()

# Initialize logging system
loggers = setup_logging(app)
prediction_logger = loggers['prediction_logger']
performance_logger = loggers['performance_logger']
security_logger = loggers['security_logger']

# Clean up old logs on startup
cleanup_old_logs()

def log_error(error, request_info=None):
    """Log detailed error information"""
    try:
        error_info = {
            'error': str(error),
            'type': type(error).__name__,
            'method': request.method if request else 'N/A',
            'url': request.url if request else 'N/A',
            'remote_addr': request.remote_addr if request else 'N/A',
            'user_agent': request.headers.get('User-Agent', 'N/A') if request else 'N/A'
        }
        
        # Log with additional context
        app.logger.error(
            f"Application Error: {error_info['error']}",
            extra={
                'request_info': error_info,
                'traceback_info': traceback.format_exc()
            }
        )
        
        # Log security events for suspicious activity
        if any(keyword in str(error).lower() for keyword in ['injection', 'script', 'attack', 'hack']):
            log_security_event(
                security_logger,
                'POTENTIAL_ATTACK',
                f"Suspicious error pattern: {str(error)}",
                error_info['remote_addr'],
                error_info['user_agent'],
                'CRITICAL'
            )
            
    except Exception as log_error:
        # Fallback logging if main logging fails
        print(f"Logging error: {log_error}")
        print(f"Original error: {error}")

def handle_api_error(func):
    """Decorator for consistent API error handling"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = datetime.now()
        try:
            result = func(*args, **kwargs)
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Log successful API calls
            log_performance_event(
                performance_logger,
                request.endpoint,
                request.method,
                processing_time,
                200,
                request.remote_addr,
                request.headers.get('User-Agent')
            )
            
            return result
            
        except ValueError as e:
            # Client errors (400)
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            log_error(e, request)
            
            log_performance_event(
                performance_logger,
                request.endpoint,
                request.method,
                processing_time,
                400,
                request.remote_addr,
                request.headers.get('User-Agent')
            )
            
            return jsonify({
                'success': False,
                'error': 'Invalid input data',
                'details': str(e),
                'error_type': 'validation_error'
            }), 400
            
        except FileNotFoundError as e:
            # Missing files (503)
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            log_error(e, request)
            
            log_performance_event(
                performance_logger,
                request.endpoint,
                request.method,
                processing_time,
                503,
                request.remote_addr,
                request.headers.get('User-Agent')
            )
            
            return jsonify({
                'success': False,
                'error': 'Required model files not found',
                'details': 'Please ensure all models are trained and available',
                'error_type': 'missing_models'
            }), 503
            
        except MemoryError as e:
            # Memory issues (507)
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            log_error(e, request)
            
            log_security_event(
                security_logger,
                'MEMORY_EXHAUSTION',
                f"Memory error in {request.endpoint}",
                request.remote_addr,
                request.headers.get('User-Agent'),
                'ERROR'
            )
            
            log_performance_event(
                performance_logger,
                request.endpoint,
                request.method,
                processing_time,
                507,
                request.remote_addr,
                request.headers.get('User-Agent')
            )
            
            return jsonify({
                'success': False,
                'error': 'Insufficient memory to process request',
                'details': 'Try reducing batch size or contact administrator',
                'error_type': 'memory_error'
            }), 507
            
        except Exception as e:
            # General server errors (500)
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            log_error(e, request)
            
            log_prediction_event(
                prediction_logger, 
                'unknown', 
                'error', 
                0, 
                processing_time, 
                error=e,
                remote_addr=request.remote_addr
            )
            
            log_performance_event(
                performance_logger,
                request.endpoint,
                request.method,
                processing_time,
                500,
                request.remote_addr,
                request.headers.get('User-Agent')
            )
            
            return jsonify({
                'success': False,
                'error': 'An unexpected error occurred',
                'details': 'Please try again or contact support if the problem persists',
                'error_type': 'internal_error',
                'error_id': datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            }), 500
            
    return wrapper

# Global variables to store loaded models
models = {}
preprocessor = None
feature_names = []

def load_models():
    """Load all trained models and preprocessor with comprehensive error handling"""
    global models, preprocessor, feature_names
    
    app.logger.info("Starting model loading process...")
    
    # Define required model files with fallback names
    model_files = app.config.get('MODEL_FILES', {
        'Logistic Regression': ['logistic_regression_model.pkl', 'logistic_model.pkl'],
        'SVM': ['svm_model.pkl'],
        'Random Forest': ['random_forest_model.pkl']
    })
    
    preprocessor_files = app.config.get('PREPROCESSOR_FILES', ['preprocessor.pkl'])
    models_dir = app.config.get('MODELS_DIR', 'models')
    
    missing_files = []
    loaded_models = {}
    loading_errors = []
    
    # Check models directory exists
    if not os.path.exists(models_dir):
        error_msg = f"Models directory does not exist: {models_dir}. Please run train_models.py first."
        app.logger.error(error_msg)
        print(f"✗ {error_msg}")
        return False
    
    # Check and load models
    for model_name, file_list in model_files.items():
        model_loaded = False
        for filename in file_list:
            file_path = os.path.join(models_dir, filename)
            if os.path.exists(file_path):
                try:
                    # Check file size and permissions
                    file_size = os.path.getsize(file_path)
                    if file_size == 0:
                        app.logger.warning(f"Model file {file_path} is empty")
                        continue
                    
                    # Load model with timeout protection
                    loaded_models[model_name] = joblib.load(file_path)
                    app.logger.info(f"Successfully loaded {model_name} from {file_path} ({file_size} bytes)")
                    print(f"✓ Loaded {model_name} from {file_path}")
                    model_loaded = True
                    break
                    
                except Exception as e:
                    error_msg = f"Error loading {model_name} from {file_path}: {str(e)}"
                    app.logger.error(error_msg)
                    loading_errors.append(error_msg)
                    print(f"✗ {error_msg}")
                    continue
        
        if not model_loaded:
            missing_files.extend([os.path.join(models_dir, f) for f in file_list])
            app.logger.error(f"Could not load {model_name} - tried: {', '.join(file_list)}")
            print(f"✗ Could not load {model_name} - tried: {', '.join(file_list)}")
    
    # Check and load preprocessor
    preprocessor_loaded = False
    for filename in preprocessor_files:
        file_path = os.path.join(models_dir, filename)
        if os.path.exists(file_path):
            try:
                # Check file integrity
                file_size = os.path.getsize(file_path)
                if file_size == 0:
                    app.logger.warning(f"Preprocessor file {file_path} is empty")
                    continue
                
                preprocessor = joblib.load(file_path)
                
                # Handle different preprocessor structures
                if hasattr(preprocessor, 'get_feature_names'):
                    feature_names = preprocessor.get_feature_names()
                elif hasattr(preprocessor, 'feature_names_'):
                    feature_names = preprocessor.feature_names_
                elif hasattr(preprocessor, 'feature_names_in_'):
                    feature_names = list(preprocessor.feature_names_in_)
                else:
                    # Default feature names for Premier League data
                    feature_names = app.config.get('DEFAULT_FEATURE_NAMES', [
                        'FTHG', 'FTAG', 'HS', 'AS', 'HST', 'AST', 'HC', 'AC'
                    ])
                    app.logger.warning("Using default feature names - preprocessor doesn't have feature names")
                
                app.logger.info(f"Successfully loaded preprocessor from {file_path} ({file_size} bytes)")
                app.logger.info(f"Feature names: {feature_names}")
                print(f"✓ Loaded preprocessor from {file_path}")
                preprocessor_loaded = True
                break
                
            except Exception as e:
                error_msg = f"Error loading preprocessor from {file_path}: {str(e)}"
                app.logger.error(error_msg)
                loading_errors.append(error_msg)
                print(f"✗ {error_msg}")
                continue
    
    if not preprocessor_loaded:
        missing_files.extend([os.path.join(models_dir, f) for f in preprocessor_files])
        app.logger.error(f"Could not load preprocessor - tried: {', '.join(preprocessor_files)}")
        print(f"✗ Could not load preprocessor - tried: {', '.join(preprocessor_files)}")
    
    # Validate loaded models
    if loaded_models and preprocessor:
        try:
            # Test models with dummy data
            dummy_features = np.zeros((1, len(feature_names)))
            
            for model_name, model in loaded_models.items():
                try:
                    # Test prediction capability
                    test_pred = model.predict(dummy_features)
                    if hasattr(model, 'predict_proba'):
                        test_proba = model.predict_proba(dummy_features)
                        app.logger.info(f"Model {model_name} validation successful - supports probabilities")
                    else:
                        app.logger.warning(f"Model {model_name} does not support probability predictions")
                        
                except Exception as e:
                    app.logger.error(f"Model {model_name} failed validation: {str(e)}")
                    loading_errors.append(f"Model {model_name} validation failed: {str(e)}")
                    
        except Exception as e:
            app.logger.error(f"Model validation failed: {str(e)}")
            loading_errors.append(f"Model validation failed: {str(e)}")
    
    # Report results
    if missing_files or loading_errors:
        print("\n" + "="*60)
        print("⚠️  MODEL LOADING ISSUES DETECTED")
        print("="*60)
        
        if missing_files:
            print("Missing files:")
            for file in set(missing_files):
                print(f"  - {file}")
        
        if loading_errors:
            print("Loading errors:")
            for error in loading_errors:
                print(f"  - {error}")
        
        print("\nTo fix these issues:")
        print("1. Run 'python train_models.py' to train and save all models")
        print("2. Ensure all model files are saved in the 'models/' directory")
        print("3. Check file permissions and disk space")
        print("4. Verify Python environment has all required packages")
        print("="*60)
        
        app.logger.error(f"Model loading failed - missing files: {missing_files}, errors: {loading_errors}")
        return False
    
    # All models loaded successfully
    models = loaded_models
    app.logger.info(f"All models loaded successfully! Available: {list(models.keys())}")
    print(f"\n✓ All models loaded successfully!")
    print(f"✓ Available models: {list(models.keys())}")
    print(f"✓ Feature count: {len(feature_names)}")
    return True

@app.route('/')
def index():
    """Home page with error handling"""
    try:
        app.logger.info("Home page accessed")
        return render_template('index.html')
    except Exception as e:
        app.logger.error(f"Error rendering home page: {str(e)}")
        return render_template('500.html'), 500

@app.route('/predict')
def predict_page():
    """Prediction form page with error handling"""
    try:
        # Check if models are available
        if not models or not preprocessor:
            app.logger.warning("Prediction page accessed but models not loaded")
            return render_template('500.html'), 503
        
        app.logger.info("Prediction page accessed")
        return render_template('predict.html', features=feature_names)
    except Exception as e:
        app.logger.error(f"Error rendering prediction page: {str(e)}")
        return render_template('500.html'), 500

@app.route('/api/predict', methods=['POST'])
@handle_api_error
def predict():
    """API endpoint for predictions with comprehensive error handling"""
    start_time = datetime.now()
    
    # Check if models are loaded
    if not models or not preprocessor:
        app.logger.error("Prediction attempted but models not loaded")
        raise FileNotFoundError("Models not loaded. Please ensure all model files are available and restart the application.")
    
    # Get data from request
    try:
        data = request.get_json(force=True)
    except Exception as e:
        app.logger.warning(f"Invalid JSON in prediction request: {str(e)}")
        raise ValueError("No valid JSON data provided. Please send match statistics as JSON.")
        
    if data is None:
        raise ValueError("No JSON data provided. Please send match statistics as JSON.")
    
    # Extract model selection
    selected_model = data.get('model', 'Random Forest')
    if selected_model not in models:
        app.logger.warning(f"Invalid model requested: {selected_model}")
        raise ValueError(f'Model "{selected_model}" not available. Available models: {list(models.keys())}')
    
    # Extract and validate feature values
    features = {}
    missing_features = []
    invalid_features = []
    
    for feature in feature_names:
        if feature in data:
            try:
                value = data[feature]
                # Check if value is None or empty string
                if value is None or value == '':
                    missing_features.append(feature)
                    features[feature] = 0
                else:
                    # Try to convert to float
                    float_value = float(value)
                    # Basic validation for reasonable ranges
                    if feature in ['FTHG', 'FTAG'] and (float_value < 0 or float_value > 20):
                        app.logger.warning(f"Unusual goal value for {feature}: {float_value}")
                    features[feature] = float_value
            except (ValueError, TypeError) as e:
                invalid_features.append((feature, data[feature]))
                app.logger.warning(f"Invalid value for feature {feature}: {data[feature]}")
        else:
            missing_features.append(feature)
            features[feature] = 0  # Default value for missing features
    
    if invalid_features:
        error_details = [f'"{feat}": {val} (must be a number)' for feat, val in invalid_features]
        raise ValueError(f'Invalid values for features: {", ".join(error_details)}')
    
    # Create feature array
    feature_array = np.array([list(features.values())])
    
    # Scale features
    try:
        if hasattr(preprocessor, 'transform'):
            feature_array_scaled = preprocessor.transform(feature_array)
        elif hasattr(preprocessor, 'scaler'):
            feature_array_scaled = preprocessor.scaler.transform(feature_array)
        else:
            feature_array_scaled = feature_array  # No scaling available
            app.logger.warning("No scaling applied - preprocessor doesn't support transform")
    except Exception as e:
        app.logger.error(f"Feature scaling failed: {str(e)}")
        raise ValueError(f'Error scaling features: {str(e)}. Preprocessor may be incompatible with current feature set.')
    
    # Make prediction
    try:
        model = models[selected_model]
        prediction = model.predict(feature_array_scaled)[0]
        
        # Get probabilities
        if hasattr(model, 'predict_proba'):
            probabilities = model.predict_proba(feature_array_scaled)[0]
        else:
            probabilities = [0, 0, 0]
            probabilities[prediction] = 1.0
            app.logger.warning(f"Model {selected_model} doesn't support probability predictions")
            
    except Exception as e:
        app.logger.error(f"Prediction failed with model {selected_model}: {str(e)}")
        raise RuntimeError(f'Error making prediction: {str(e)}. Model may be corrupted or incompatible.')
    
    # Map prediction to outcome
    outcome_map = {0: 'Home Win', 1: 'Draw', 2: 'Away Win'}
    predicted_outcome = outcome_map.get(prediction, 'Unknown')
    confidence = float(max(probabilities)) * 100
    
    # Calculate processing time
    processing_time = (datetime.now() - start_time).total_seconds() * 1000
    
    # Log successful prediction
    log_prediction_event(
        prediction_logger, 
        selected_model, 
        predicted_outcome, 
        confidence, 
        processing_time,
        remote_addr=request.remote_addr
    )
    
    # Prepare response
    response = {
        'success': True,
        'model': selected_model,
        'prediction': predicted_outcome,
        'prediction_code': int(prediction),
        'probabilities': {
            'home_win': float(probabilities[0]),
            'draw': float(probabilities[1]),
            'away_win': float(probabilities[2])
        },
        'confidence': confidence,
        'processing_time_ms': round(processing_time, 2),
        'timestamp': datetime.now().isoformat()
    }
    
    # Add warning for missing features
    if missing_features:
        response['warning'] = f'Missing features filled with default values: {missing_features}'
        app.logger.info(f"Prediction completed with missing features: {missing_features}")
    
    return jsonify(response)

@app.route('/api/batch-predict', methods=['POST'])
@handle_api_error
def batch_predict():
    """Batch prediction for multiple matches with comprehensive error handling"""
    start_time = datetime.now()
    
    # Check if models are loaded
    if not models or not preprocessor:
        app.logger.error("Batch prediction attempted but models not loaded")
        raise FileNotFoundError("Models not loaded. Please ensure all model files are available and restart the application.")
    
    try:
        data = request.get_json(force=True)
    except Exception as e:
        app.logger.warning(f"Invalid JSON in batch prediction request: {str(e)}")
        raise ValueError("No valid JSON data provided. Please send match statistics as JSON.")
        
    if data is None:
        raise ValueError("No JSON data provided. Please send match statistics as JSON.")
    
    matches = data.get('matches', [])
    if not matches:
        raise ValueError("No matches provided in the request.")
    
    # Validate batch size
    max_batch_size = app.config.get('BATCH_SIZE_LIMIT', 100)
    if len(matches) > max_batch_size:
        raise ValueError(f"Batch size too large. Maximum {max_batch_size} matches allowed, received {len(matches)}")
    
    selected_model = data.get('model', 'Random Forest')
    if selected_model not in models:
        app.logger.warning(f"Invalid model requested for batch: {selected_model}")
        raise ValueError(f'Model "{selected_model}" not available. Available models: {list(models.keys())}')
    
    results = []
    errors = []
    processing_times = []
    
    app.logger.info(f"Starting batch prediction for {len(matches)} matches using {selected_model}")
    
    for i, match in enumerate(matches):
        match_start_time = datetime.now()
        try:
            # Extract features
            features = {}
            missing_features = []
            invalid_features = []
            
            for feature in feature_names:
                if feature in match:
                    try:
                        value = match[feature]
                        # Check if value is None or empty string
                        if value is None or value == '':
                            missing_features.append(feature)
                            features[feature] = 0
                        else:
                            # Try to convert to float
                            float_value = float(value)
                            # Basic validation for reasonable ranges
                            if feature in ['FTHG', 'FTAG'] and (float_value < 0 or float_value > 20):
                                app.logger.warning(f"Match {i}: Unusual goal value for {feature}: {float_value}")
                            features[feature] = float_value
                    except (ValueError, TypeError) as e:
                        invalid_features.append((feature, match[feature]))
                        app.logger.warning(f"Match {i}: Invalid value for feature {feature}: {match[feature]}")
                else:
                    missing_features.append(feature)
                    features[feature] = 0
            
            if invalid_features:
                error_details = [f'"{feat}": {val}' for feat, val in invalid_features]
                errors.append(f'Match {i}: Invalid values for features: {", ".join(error_details)}')
                continue
            
            # Create feature array
            feature_array = np.array([list(features.values())])
            
            # Scale features
            if hasattr(preprocessor, 'transform'):
                feature_array_scaled = preprocessor.transform(feature_array)
            elif hasattr(preprocessor, 'scaler'):
                feature_array_scaled = preprocessor.scaler.transform(feature_array)
            else:
                feature_array_scaled = feature_array
            
            # Make prediction
            model = models[selected_model]
            prediction = model.predict(feature_array_scaled)[0]
            
            # Get probabilities
            if hasattr(model, 'predict_proba'):
                probabilities = model.predict_proba(feature_array_scaled)[0]
            else:
                probabilities = [0, 0, 0]
                probabilities[prediction] = 1.0
            
            # Map prediction
            outcome_map = {0: 'Home Win', 1: 'Draw', 2: 'Away Win'}
            
            match_processing_time = (datetime.now() - match_start_time).total_seconds() * 1000
            processing_times.append(match_processing_time)
            
            result = {
                'match_id': match.get('id', i),
                'prediction': outcome_map.get(prediction, 'Unknown'),
                'prediction_code': int(prediction),
                'probabilities': {
                    'home_win': float(probabilities[0]),
                    'draw': float(probabilities[1]),
                    'away_win': float(probabilities[2])
                },
                'confidence': float(max(probabilities)) * 100,
                'processing_time_ms': round(match_processing_time, 2)
            }
            
            if missing_features:
                result['warning'] = f'Missing features filled with defaults: {missing_features}'
            
            results.append(result)
            
        except Exception as e:
            error_msg = f'Match {i}: {str(e)}'
            errors.append(error_msg)
            app.logger.error(f"Batch prediction error for match {i}: {str(e)}")
            continue
    
    total_processing_time = (datetime.now() - start_time).total_seconds() * 1000
    avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
    
    # Log batch prediction results
    log_prediction_event(
        prediction_logger,
        selected_model, 
        f"batch_{len(results)}_successful", 
        avg_processing_time, 
        total_processing_time,
        batch_size=len(matches),
        error=f"{len(errors)} errors" if errors else None,
        remote_addr=request.remote_addr
    )
    
    response = {
        'success': True,
        'model': selected_model,
        'predictions': results,
        'processed_count': len(results),
        'total_count': len(matches),
        'success_rate': (len(results) / len(matches)) * 100 if matches else 0,
        'total_processing_time_ms': round(total_processing_time, 2),
        'average_processing_time_ms': round(avg_processing_time, 2),
        'timestamp': datetime.now().isoformat()
    }
    
    if errors:
        response['errors'] = errors
        response['warning'] = f'{len(errors)} matches failed to process'
        app.logger.warning(f"Batch prediction completed with {len(errors)} errors out of {len(matches)} matches")
    else:
        app.logger.info(f"Batch prediction completed successfully for all {len(matches)} matches")
    
    return jsonify(response)

@app.route('/about')
def about():
    """About page with project information"""
    try:
        app.logger.info("About page accessed")
        return render_template('about.html')
    except Exception as e:
        app.logger.error(f"Error rendering about page: {str(e)}")
        return render_template('500.html'), 500

@app.route('/api/models')
@handle_api_error
def get_models():
    """Get information about available models and system status"""
    model_info = {
        'available_models': list(models.keys()) if models else [],
        'features': feature_names if feature_names else [],
        'feature_count': len(feature_names) if feature_names else 0,
        'models_loaded': bool(models and preprocessor),
        'system_status': 'healthy' if (models and preprocessor) else 'models_not_loaded'
    }
    
    # Add model details if available
    if models:
        model_details = {}
        for name, model in models.items():
            try:
                classes = getattr(model, 'classes_', None)
                if classes is not None and hasattr(classes, 'tolist'):
                    classes = classes.tolist()
                
                model_details[name] = {
                    'type': type(model).__name__,
                    'has_predict_proba': hasattr(model, 'predict_proba'),
                    'classes': classes,
                    'n_features': getattr(model, 'n_features_in_', len(feature_names))
                }
            except Exception as e:
                app.logger.warning(f"Error getting details for model {name}: {str(e)}")
                model_details[name] = {
                    'type': type(model).__name__,
                    'error': f'Could not retrieve details: {str(e)}'
                }
        model_info['model_details'] = model_details
    
    # Add system health information
    model_info['system_health'] = {
        'models_directory_exists': os.path.exists('models'),
        'logs_directory_exists': os.path.exists('logs'),
        'memory_usage_mb': get_memory_usage(),
        'uptime_seconds': get_uptime()
    }
    
    app.logger.info("Model information requested")
    return jsonify(model_info)

@app.route('/api/health')
@handle_api_error
def health_check():
    """Health check endpoint for monitoring"""
    # Perform comprehensive health checks
    health_status = 'healthy'
    issues = []
    
    # Check models
    if not models:
        health_status = 'unhealthy'
        issues.append('No models loaded')
    
    if not preprocessor:
        health_status = 'unhealthy'
        issues.append('No preprocessor loaded')
    
    # Check file system
    if not os.path.exists('models'):
        health_status = 'unhealthy'
        issues.append('Models directory missing')
    
    # Check memory usage
    memory_mb = get_memory_usage()
    memory_threshold = app.config.get('MEMORY_WARNING_THRESHOLD_MB', 1000)
    if memory_mb > memory_threshold:
        health_status = 'warning'
        issues.append(f'High memory usage: {memory_mb}MB')
    
    # Test model functionality if available
    model_test_results = {}
    if models and preprocessor:
        for model_name, model in models.items():
            try:
                # Quick test with dummy data
                dummy_data = np.zeros((1, len(feature_names)))
                test_pred = model.predict(dummy_data)
                model_test_results[model_name] = 'ok'
            except Exception as e:
                model_test_results[model_name] = f'error: {str(e)}'
                health_status = 'unhealthy'
                issues.append(f'Model {model_name} test failed')
    
    status = {
        'status': health_status,
        'models_loaded': bool(models),
        'preprocessor_loaded': bool(preprocessor),
        'available_models': list(models.keys()) if models else [],
        'feature_count': len(feature_names) if feature_names else 0,
        'model_tests': model_test_results,
        'memory_usage_mb': memory_mb,
        'uptime_seconds': get_uptime(),
        'issues': issues if issues else None,
        'timestamp': datetime.now().isoformat()
    }
    
    status_code = 200 if health_status == 'healthy' else (503 if health_status == 'unhealthy' else 200)
    
    if issues:
        app.logger.warning(f"Health check found issues: {issues}")
    else:
        app.logger.info("Health check passed")
    
    return jsonify(status), status_code

def get_memory_usage():
    """Get current memory usage in MB"""
    try:
        import psutil
        process = psutil.Process(os.getpid())
        return round(process.memory_info().rss / 1024 / 1024, 2)
    except ImportError:
        return 0  # psutil not available

def get_uptime():
    """Get application uptime in seconds"""
    try:
        return round((datetime.now() - app_start_time).total_seconds(), 2)
    except:
        return 0

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    app.logger.warning(f"404 error: {request.url} - {request.remote_addr}")
    
    # Return JSON for API requests
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'error': 'Endpoint not found',
            'details': f'The requested API endpoint {request.path} does not exist',
            'available_endpoints': [
                '/api/predict',
                '/api/batch-predict', 
                '/api/models',
                '/api/health'
            ]
        }), 404
    
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    app.logger.error(f"500 error: {str(error)} - {request.url} - {request.remote_addr}")
    
    # Return JSON for API requests
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'details': 'An unexpected error occurred on the server',
            'error_id': datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        }), 500
    
    return render_template('500.html'), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle request too large errors"""
    app.logger.warning(f"413 error: Request too large - {request.remote_addr}")
    
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'error': 'Request too large',
            'details': 'The request payload is too large. Please reduce batch size or data size.',
            'max_content_length': app.config.get('MAX_CONTENT_LENGTH', 'Not set')
        }), 413
    
    return render_template('500.html'), 413

@app.errorhandler(429)
def rate_limit_exceeded(error):
    """Handle rate limiting errors"""
    app.logger.warning(f"429 error: Rate limit exceeded - {request.remote_addr}")
    
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'error': 'Rate limit exceeded',
            'details': 'Too many requests. Please wait before making another request.',
            'retry_after': 60
        }), 429
    
    return render_template('500.html'), 429

@app.before_request
def log_request_info():
    """Log request information for monitoring"""
    # Skip logging for static files and health checks
    if request.endpoint in ['static', 'health_check']:
        return
    
    # Store request start time for performance monitoring
    request.start_time = datetime.now()
    
    app.logger.info(f"Request: {request.method} {request.path} - {request.remote_addr}")
    
    # Log suspicious activity
    user_agent = request.headers.get('User-Agent', '')
    if any(suspicious in user_agent.lower() for suspicious in ['bot', 'crawler', 'scanner', 'hack']):
        log_security_event(
            security_logger,
            'SUSPICIOUS_USER_AGENT',
            f"Suspicious user agent: {user_agent}",
            request.remote_addr,
            user_agent,
            'WARNING'
        )

@app.after_request
def log_response_info(response):
    """Log response information for monitoring"""
    # Skip logging for static files and health checks
    if request.endpoint in ['static', 'health_check']:
        return response
    
    # Calculate processing time
    processing_time = 0
    if hasattr(request, 'start_time'):
        processing_time = (datetime.now() - request.start_time).total_seconds() * 1000
    
    app.logger.info(f"Response: {response.status_code} - {request.method} {request.path} - {processing_time:.2f}ms")
    
    # Log performance for non-API endpoints
    if not request.path.startswith('/api/'):
        log_performance_event(
            performance_logger,
            request.endpoint or request.path,
            request.method,
            processing_time,
            response.status_code,
            request.remote_addr,
            request.headers.get('User-Agent')
        )
    
    # Log slow requests
    if processing_time > 5000:  # 5 seconds
        log_security_event(
            security_logger,
            'SLOW_REQUEST',
            f"Slow request: {processing_time:.2f}ms for {request.method} {request.path}",
            request.remote_addr,
            request.headers.get('User-Agent'),
            'WARNING'
        )
    
    return response

# Global variable to track application start time
app_start_time = datetime.now()

if __name__ == '__main__':
    print("="*60)
    print("PREMIER LEAGUE MATCH PREDICTION - WEB APP")
    print("="*60)
    
    # Load models with detailed feedback
    print("Loading models and preprocessor...")
    app.logger.info("Application startup initiated")
    
    if load_models():
        print(f"\n✓ System ready!")
        print(f"✓ Available models: {list(models.keys())}")
        print(f"✓ Feature count: {len(feature_names)}")
        print(f"✓ Features: {', '.join(feature_names[:5])}{'...' if len(feature_names) > 5 else ''}")
        print("\nStarting Flask server...")
        print("="*60)
        print(f"🌐 Web Interface: http://{app.config.get('HOST', 'localhost')}:{app.config.get('PORT', 5000)}")
        print(f"🔗 API Docs: http://{app.config.get('HOST', 'localhost')}:{app.config.get('PORT', 5000)}/api/models")
        print(f"❤️  Health Check: http://{app.config.get('HOST', 'localhost')}:{app.config.get('PORT', 5000)}/api/health")
        print(f"📊 Logs Directory: ./{app.config.get('LOG_DIR', 'logs')}/")
        print("="*60)
        
        app.logger.info(f"Application started successfully with {len(models)} models")
        app.logger.info(f"Available models: {list(models.keys())}")
        app.logger.info(f"Feature count: {len(feature_names)}")
        
        # Run app
        try:
            app.run(
                debug=app.config.get('DEBUG', False),
                host=app.config.get('HOST', '0.0.0.0'),
                port=app.config.get('PORT', 5000)
            )
        except KeyboardInterrupt:
            app.logger.info("Application shutdown requested by user")
            print("\n" + "="*60)
            print("🛑 Application shutdown")
            print("="*60)
        except Exception as e:
            app.logger.error(f"Application startup failed: {str(e)}")
            print(f"\n❌ Application startup failed: {str(e)}")
            sys.exit(1)
    else:
        print("\n" + "="*60)
        print("❌ STARTUP FAILED")
        print("="*60)
        print("The application cannot start without the required model files.")
        print("\nTo resolve this issue:")
        print("1. Run: python train_models.py")
        print("2. Wait for training to complete")
        print("3. Restart this application")
        print("="*60)
        
        app.logger.error("Application startup failed - models could not be loaded")
        sys.exit(1)