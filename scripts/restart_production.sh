#!/bin/bash

# Premier League Match Prediction Application
# Production restart script

set -e  # Exit on any error

# Configuration
APP_NAME="premier-league-predictor"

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

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Main function
main() {
    log "Restarting production instance of $APP_NAME..."
    
    # Stop application
    log "Stopping application..."
    if [ -f "$SCRIPT_DIR/stop_production.sh" ]; then
        bash "$SCRIPT_DIR/stop_production.sh"
    else
        error "Stop script not found: $SCRIPT_DIR/stop_production.sh"
        exit 1
    fi
    
    # Wait a moment
    sleep 2
    
    # Start application
    log "Starting application..."
    if [ -f "$SCRIPT_DIR/start_production.sh" ]; then
        bash "$SCRIPT_DIR/start_production.sh"
    else
        error "Start script not found: $SCRIPT_DIR/start_production.sh"
        exit 1
    fi
    
    success "Production restart completed successfully!"
}

# Handle command line arguments
case "${1:-restart}" in
    "restart")
        main
        ;;
    "reload")
        # Graceful reload using SIGHUP
        PID_FILE="logs/app.pid"
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            if ps -p "$PID" > /dev/null 2>&1; then
                log "Sending reload signal to process $PID..."
                kill -HUP "$PID"
                success "Reload signal sent"
            else
                error "Process not running"
                exit 1
            fi
        else
            error "PID file not found"
            exit 1
        fi
        ;;
    *)
        echo "Usage: $0 {restart|reload}"
        echo ""
        echo "Commands:"
        echo "  restart - Stop and start the application (default)"
        echo "  reload  - Gracefully reload the application (SIGHUP)"
        exit 1
        ;;
esac