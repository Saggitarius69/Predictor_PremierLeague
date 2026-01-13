#!/bin/bash

# Premier League Match Prediction Application
# Production startup script

set -e  # Exit on any error

# Configuration
APP_NAME="premier-league-predictor"
LOG_DIR="logs"
PID_FILE="$LOG_DIR/app.pid"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if running as root
check_root() {
    if [[ $EUID -eq 0 ]]; then
        warning "Running as root. Consider using a dedicated user for security."
    fi
}

# Load environment variables
load_environment() {
    if [ -f ".env" ]; then
        log "Loading environment variables from .env"
        export $(cat .env | grep -v '^#' | xargs)
    else
        warning ".env file not found. Using default configuration."
    fi
    
    # Set defaults
    export FLASK_ENV=${FLASK_ENV:-production}
    export HOST=${HOST:-0.0.0.0}
    export PORT=${PORT:-8000}
    export WORKERS=${WORKERS:-4}
    export LOG_LEVEL=${LOG_LEVEL:-INFO}
}

# Pre-flight checks
preflight_checks() {
    log "Running pre-flight checks..."
    
    # Check Python version
    PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
    log "Python version: $PYTHON_VERSION"
    
    # Check if virtual environment is activated
    if [[ "$VIRTUAL_ENV" != "" ]]; then
        log "Virtual environment: $VIRTUAL_ENV"
    else
        warning "No virtual environment detected. Consider using one for isolation."
    fi
    
    # Check required directories
    for dir in models logs data; do
        if [ ! -d "$dir" ]; then
            log "Creating directory: $dir"
            mkdir -p "$dir"
        fi
    done
    
    # Check model files
    MODEL_COUNT=$(find models -name "*.pkl" 2>/dev/null | wc -l)
    if [ "$MODEL_COUNT" -eq 0 ]; then
        error "No model files found in models/ directory"
        error "Please run 'python train_models.py' first"
        exit 1
    else
        log "Found $MODEL_COUNT model files"
    fi
    
    # Check disk space
    DISK_USAGE=$(df -h . | awk 'NR==2 {print $5}' | sed 's/%//')
    if [ "$DISK_USAGE" -gt 90 ]; then
        error "Disk usage is critically high: ${DISK_USAGE}%"
        exit 1
    elif [ "$DISK_USAGE" -gt 80 ]; then
        warning "Disk usage is high: ${DISK_USAGE}%"
    fi
    
    # Check memory
    if command -v free &> /dev/null; then
        AVAILABLE_MEMORY=$(free -m | awk 'NR==2{printf "%.0f", $7}')
        if [ "$AVAILABLE_MEMORY" -lt 1000 ]; then
            warning "Available memory is low: ${AVAILABLE_MEMORY}MB"
        fi
    fi
    
    success "Pre-flight checks completed"
}

# Check if application is already running
check_running() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            error "Application is already running (PID: $PID)"
            error "Use 'scripts/stop_production.sh' to stop it first"
            exit 1
        else
            log "Removing stale PID file"
            rm -f "$PID_FILE"
        fi
    fi
}

# Start application
start_application() {
    log "Starting $APP_NAME in production mode..."
    
    # Create log directory if it doesn't exist
    mkdir -p "$LOG_DIR"
    
    # Start with gunicorn
    log "Starting gunicorn with $WORKERS workers on $HOST:$PORT"
    
    gunicorn \
        --config gunicorn_config.py \
        --bind "$HOST:$PORT" \
        --workers "$WORKERS" \
        --daemon \
        --pid "$PID_FILE" \
        --access-logfile "$LOG_DIR/gunicorn_access.log" \
        --error-logfile "$LOG_DIR/gunicorn_error.log" \
        --log-level "$LOG_LEVEL" \
        app:app
    
    # Wait a moment for startup
    sleep 3
    
    # Check if process started successfully
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            success "Application started successfully (PID: $PID)"
        else
            error "Application failed to start"
            exit 1
        fi
    else
        error "PID file not created. Application may have failed to start"
        exit 1
    fi
}

# Health check
health_check() {
    log "Performing health check..."
    
    # Wait for application to be ready
    for i in {1..30}; do
        if curl -f "http://$HOST:$PORT/api/health" > /dev/null 2>&1; then
            success "Health check passed"
            return 0
        fi
        log "Waiting for application to be ready... ($i/30)"
        sleep 2
    done
    
    error "Health check failed after 60 seconds"
    return 1
}

# Show application information
show_info() {
    log "Application Information:"
    echo "=========================="
    echo "Application: $APP_NAME"
    echo "Environment: $FLASK_ENV"
    echo "Host: $HOST"
    echo "Port: $PORT"
    echo "Workers: $WORKERS"
    echo "PID File: $PID_FILE"
    echo "Log Level: $LOG_LEVEL"
    echo ""
    echo "URLs:"
    echo "  Web Interface: http://$HOST:$PORT"
    echo "  Health Check: http://$HOST:$PORT/api/health"
    echo "  API Models: http://$HOST:$PORT/api/models"
    echo ""
    echo "Management:"
    echo "  Stop: scripts/stop_production.sh"
    echo "  Restart: scripts/restart_production.sh"
    echo "  Logs: tail -f $LOG_DIR/gunicorn_error.log"
    echo "  Status: ps -p \$(cat $PID_FILE)"
    echo "=========================="
}

# Setup log rotation
setup_log_rotation() {
    log "Setting up log rotation..."
    
    # Create logrotate configuration
    cat > /tmp/premier-league-logrotate << EOF
$PWD/$LOG_DIR/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 $(whoami) $(whoami)
    postrotate
        if [ -f $PWD/$PID_FILE ]; then
            kill -USR1 \$(cat $PWD/$PID_FILE)
        fi
    endscript
}
EOF
    
    # Install logrotate configuration (requires sudo)
    if command -v sudo &> /dev/null; then
        sudo cp /tmp/premier-league-logrotate /etc/logrotate.d/premier-league-predictor
        log "Log rotation configured"
    else
        warning "Cannot install log rotation (sudo not available)"
    fi
    
    rm -f /tmp/premier-league-logrotate
}

# Main function
main() {
    log "Starting production deployment of $APP_NAME..."
    
    check_root
    load_environment
    preflight_checks
    check_running
    start_application
    
    if health_check; then
        show_info
        setup_log_rotation
        success "Production startup completed successfully!"
        
        # Show real-time logs for a few seconds
        log "Showing recent logs (press Ctrl+C to exit):"
        sleep 2
        tail -f "$LOG_DIR/gunicorn_error.log" "$LOG_DIR/app.log" 2>/dev/null || true
    else
        error "Production startup failed!"
        
        # Show error logs
        log "Recent error logs:"
        tail -20 "$LOG_DIR/gunicorn_error.log" 2>/dev/null || echo "No error logs found"
        
        # Cleanup
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            if ps -p "$PID" > /dev/null 2>&1; then
                log "Stopping failed application..."
                kill "$PID"
            fi
            rm -f "$PID_FILE"
        fi
        
        exit 1
    fi
}

# Handle script interruption
cleanup() {
    log "Script interrupted"
    exit 1
}

trap cleanup INT TERM

# Run main function
main