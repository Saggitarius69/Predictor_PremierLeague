#!/bin/bash

# Premier League Match Prediction Application
# Production stop script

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

# Stop application
stop_application() {
    log "Stopping $APP_NAME..."
    
    if [ ! -f "$PID_FILE" ]; then
        warning "PID file not found. Application may not be running."
        return 1
    fi
    
    PID=$(cat "$PID_FILE")
    
    if ! ps -p "$PID" > /dev/null 2>&1; then
        warning "Process $PID is not running. Removing stale PID file."
        rm -f "$PID_FILE"
        return 1
    fi
    
    log "Sending TERM signal to process $PID..."
    kill -TERM "$PID"
    
    # Wait for graceful shutdown
    for i in {1..30}; do
        if ! ps -p "$PID" > /dev/null 2>&1; then
            success "Application stopped gracefully"
            rm -f "$PID_FILE"
            return 0
        fi
        log "Waiting for graceful shutdown... ($i/30)"
        sleep 1
    done
    
    # Force kill if graceful shutdown failed
    warning "Graceful shutdown failed. Forcing termination..."
    kill -KILL "$PID" 2>/dev/null || true
    
    # Wait a bit more
    sleep 2
    
    if ps -p "$PID" > /dev/null 2>&1; then
        error "Failed to stop process $PID"
        return 1
    else
        success "Application stopped forcefully"
        rm -f "$PID_FILE"
        return 0
    fi
}

# Check application status
check_status() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            log "Application is running (PID: $PID)"
            return 0
        else
            log "PID file exists but process is not running"
            rm -f "$PID_FILE"
            return 1
        fi
    else
        log "Application is not running (no PID file)"
        return 1
    fi
}

# Main function
main() {
    log "Stopping production instance of $APP_NAME..."
    
    if check_status; then
        if stop_application; then
            success "Production stop completed successfully!"
        else
            error "Failed to stop application"
            exit 1
        fi
    else
        warning "Application is not running"
    fi
}

# Handle command line arguments
case "${1:-stop}" in
    "stop")
        main
        ;;
    "status")
        check_status
        ;;
    "force")
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            log "Force killing process $PID..."
            kill -KILL "$PID" 2>/dev/null || true
            rm -f "$PID_FILE"
            success "Application force stopped"
        else
            warning "No PID file found"
        fi
        ;;
    *)
        echo "Usage: $0 {stop|status|force}"
        echo ""
        echo "Commands:"
        echo "  stop   - Gracefully stop the application (default)"
        echo "  status - Check if application is running"
        echo "  force  - Force kill the application"
        exit 1
        ;;
esac