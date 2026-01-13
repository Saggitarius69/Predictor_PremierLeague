#!/bin/bash

# Premier League Match Prediction Application
# Deployment script for production environments

set -e  # Exit on any error

# Configuration
APP_NAME="premier-league-predictor"
DOCKER_IMAGE="$APP_NAME:latest"
BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"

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
        error "This script should not be run as root for security reasons"
        exit 1
    fi
}

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check if user is in docker group
    if ! groups $USER | grep -q docker; then
        error "User $USER is not in the docker group. Please add user to docker group:"
        error "sudo usermod -aG docker $USER"
        error "Then log out and log back in."
        exit 1
    fi
    
    success "Prerequisites check passed"
}

# Create backup of current deployment
create_backup() {
    log "Creating backup of current deployment..."
    
    mkdir -p "$BACKUP_DIR"
    
    # Backup models if they exist
    if [ -d "models" ]; then
        cp -r models "$BACKUP_DIR/"
        log "Backed up models directory"
    fi
    
    # Backup logs if they exist
    if [ -d "logs" ]; then
        cp -r logs "$BACKUP_DIR/"
        log "Backed up logs directory"
    fi
    
    # Backup data if it exists
    if [ -d "data" ]; then
        cp -r data "$BACKUP_DIR/"
        log "Backed up data directory"
    fi
    
    # Backup environment file if it exists
    if [ -f ".env" ]; then
        cp .env "$BACKUP_DIR/"
        log "Backed up .env file"
    fi
    
    success "Backup created at $BACKUP_DIR"
}

# Setup environment
setup_environment() {
    log "Setting up environment..."
    
    # Create .env file if it doesn't exist
    if [ ! -f ".env" ]; then
        log "Creating .env file from template..."
        cp .env.example .env
        
        # Generate secret key
        SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
        sed -i "s/your-secret-key-here/$SECRET_KEY/" .env
        
        warning "Please review and customize the .env file before continuing"
        warning "Press Enter to continue after reviewing .env file..."
        read
    fi
    
    # Create necessary directories
    mkdir -p models logs data static/css static/js templates
    
    success "Environment setup completed"
}

# Build Docker image
build_image() {
    log "Building Docker image..."
    
    docker build -t "$DOCKER_IMAGE" .
    
    success "Docker image built successfully"
}

# Deploy application
deploy_application() {
    log "Deploying application..."
    
    # Stop existing containers
    docker-compose down --remove-orphans
    
    # Start new containers
    docker-compose up -d
    
    # Wait for application to be ready
    log "Waiting for application to be ready..."
    sleep 30
    
    # Check health
    if curl -f http://localhost:5000/api/health > /dev/null 2>&1; then
        success "Application deployed successfully and is healthy"
    else
        error "Application deployment failed - health check failed"
        log "Checking logs..."
        docker-compose logs app
        exit 1
    fi
}

# Run post-deployment checks
post_deployment_checks() {
    log "Running post-deployment checks..."
    
    # Check if models are loaded
    if curl -s http://localhost:5000/api/models | grep -q '"models_loaded":true'; then
        success "Models are loaded successfully"
    else
        warning "Models are not loaded. You may need to train models first:"
        warning "docker-compose exec app python train_models.py"
    fi
    
    # Check disk space
    DISK_USAGE=$(df -h . | awk 'NR==2 {print $5}' | sed 's/%//')
    if [ "$DISK_USAGE" -gt 80 ]; then
        warning "Disk usage is high: ${DISK_USAGE}%"
    fi
    
    # Check memory usage
    if command -v free &> /dev/null; then
        MEMORY_USAGE=$(free | grep Mem | awk '{printf "%.0f", $3/$2 * 100.0}')
        if [ "$MEMORY_USAGE" -gt 80 ]; then
            warning "Memory usage is high: ${MEMORY_USAGE}%"
        fi
    fi
    
    success "Post-deployment checks completed"
}

# Show deployment information
show_deployment_info() {
    log "Deployment Information:"
    echo "=========================="
    echo "Application: $APP_NAME"
    echo "Docker Image: $DOCKER_IMAGE"
    echo "Web Interface: http://localhost:5000"
    echo "API Health Check: http://localhost:5000/api/health"
    echo "API Documentation: http://localhost:5000/api/models"
    echo "Logs: docker-compose logs -f app"
    echo "Stop: docker-compose down"
    echo "=========================="
}

# Cleanup function
cleanup() {
    log "Cleaning up..."
    # Add any cleanup tasks here
}

# Main deployment function
main() {
    log "Starting deployment of $APP_NAME..."
    
    check_root
    check_prerequisites
    create_backup
    setup_environment
    build_image
    deploy_application
    post_deployment_checks
    show_deployment_info
    
    success "Deployment completed successfully!"
}

# Handle script interruption
trap cleanup EXIT

# Parse command line arguments
case "${1:-deploy}" in
    "deploy")
        main
        ;;
    "backup")
        create_backup
        ;;
    "build")
        build_image
        ;;
    "health")
        curl -f http://localhost:5000/api/health || exit 1
        ;;
    "logs")
        docker-compose logs -f app
        ;;
    "stop")
        docker-compose down
        ;;
    "restart")
        docker-compose restart
        ;;
    *)
        echo "Usage: $0 {deploy|backup|build|health|logs|stop|restart}"
        echo ""
        echo "Commands:"
        echo "  deploy  - Full deployment (default)"
        echo "  backup  - Create backup only"
        echo "  build   - Build Docker image only"
        echo "  health  - Check application health"
        echo "  logs    - Show application logs"
        echo "  stop    - Stop application"
        echo "  restart - Restart application"
        exit 1
        ;;
esac