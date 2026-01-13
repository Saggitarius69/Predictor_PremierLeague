@echo off
REM Premier League Match Prediction Application
REM Windows deployment script for production environments

setlocal enabledelayedexpansion

REM Configuration
set APP_NAME=premier-league-predictor
set DOCKER_IMAGE=%APP_NAME%:latest
set BACKUP_DIR=backups\%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%

REM Remove spaces from backup directory name
set BACKUP_DIR=%BACKUP_DIR: =0%

echo [%date% %time%] Starting deployment of %APP_NAME%...

REM Check prerequisites
echo [%date% %time%] Checking prerequisites...

REM Check Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

REM Check Docker Compose
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

echo [SUCCESS] Prerequisites check passed

REM Create backup of current deployment
echo [%date% %time%] Creating backup of current deployment...

if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

REM Backup models if they exist
if exist "models" (
    xcopy /E /I "models" "%BACKUP_DIR%\models" >nul
    echo [%date% %time%] Backed up models directory
)

REM Backup logs if they exist
if exist "logs" (
    xcopy /E /I "logs" "%BACKUP_DIR%\logs" >nul
    echo [%date% %time%] Backed up logs directory
)

REM Backup data if it exists
if exist "data" (
    xcopy /E /I "data" "%BACKUP_DIR%\data" >nul
    echo [%date% %time%] Backed up data directory
)

REM Backup environment file if it exists
if exist ".env" (
    copy ".env" "%BACKUP_DIR%\" >nul
    echo [%date% %time%] Backed up .env file
)

echo [SUCCESS] Backup created at %BACKUP_DIR%

REM Setup environment
echo [%date% %time%] Setting up environment...

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo [%date% %time%] Creating .env file from template...
    copy ".env.example" ".env" >nul
    
    REM Generate secret key (simplified for Windows)
    echo [WARNING] Please manually set SECRET_KEY in .env file
    echo [WARNING] Press any key to continue after reviewing .env file...
    pause >nul
)

REM Create necessary directories
if not exist "models" mkdir "models"
if not exist "logs" mkdir "logs"
if not exist "data" mkdir "data"
if not exist "static\css" mkdir "static\css"
if not exist "static\js" mkdir "static\js"
if not exist "templates" mkdir "templates"

echo [SUCCESS] Environment setup completed

REM Build Docker image
echo [%date% %time%] Building Docker image...

docker build -t %DOCKER_IMAGE% .
if errorlevel 1 (
    echo [ERROR] Docker image build failed
    exit /b 1
)

echo [SUCCESS] Docker image built successfully

REM Deploy application
echo [%date% %time%] Deploying application...

REM Stop existing containers
docker-compose down --remove-orphans

REM Start new containers
docker-compose up -d
if errorlevel 1 (
    echo [ERROR] Application deployment failed
    exit /b 1
)

REM Wait for application to be ready
echo [%date% %time%] Waiting for application to be ready...
timeout /t 30 /nobreak >nul

REM Check health
curl -f http://localhost:5000/api/health >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Application deployment failed - health check failed
    echo [%date% %time%] Checking logs...
    docker-compose logs app
    exit /b 1
)

echo [SUCCESS] Application deployed successfully and is healthy

REM Run post-deployment checks
echo [%date% %time%] Running post-deployment checks...

REM Check if models are loaded
curl -s http://localhost:5000/api/models | findstr "models_loaded.*true" >nul
if errorlevel 1 (
    echo [WARNING] Models are not loaded. You may need to train models first:
    echo [WARNING] docker-compose exec app python train_models.py
) else (
    echo [SUCCESS] Models are loaded successfully
)

echo [SUCCESS] Post-deployment checks completed

REM Show deployment information
echo [%date% %time%] Deployment Information:
echo ==========================
echo Application: %APP_NAME%
echo Docker Image: %DOCKER_IMAGE%
echo Web Interface: http://localhost:5000
echo API Health Check: http://localhost:5000/api/health
echo API Documentation: http://localhost:5000/api/models
echo Logs: docker-compose logs -f app
echo Stop: docker-compose down
echo ==========================

echo [SUCCESS] Deployment completed successfully!

endlocal