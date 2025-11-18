@echo off
REM ChatTTS API Docker Runner - Windows Batch Script

setlocal enabledelayedexpansion

REM Configuration
set DOCKER_IMAGE_NAME=chattts-api
set DOCKER_CONTAINER_NAME=chattts-api-container
set DOCKER_TAG=latest
set API_PORT=8000
set API_URL=http://localhost:%API_PORT%

REM Color codes (using echo tricks since Windows CMD doesn't support ANSI colors well)
REM We'll use simple prefixes instead

echo.
echo ============================================================
echo ChatTTS API Docker Runner
echo ============================================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not in PATH.
    echo Please install Docker Desktop for Windows.
    pause
    exit /b 1
)

echo [INFO] Docker is installed: %DATE% %TIME%

REM Get command from arguments
set COMMAND=%1
if "%COMMAND%"=="" set COMMAND=run

REM Process commands
if "%COMMAND%"=="build" goto BUILD
if "%COMMAND%"=="run" goto RUN
if "%COMMAND%"=="stop" goto STOP
if "%COMMAND%"=="restart" goto RESTART
if "%COMMAND%"=="logs" goto LOGS
if "%COMMAND%"=="clean" goto CLEAN
if "%COMMAND%"=="help" goto HELP
if "%COMMAND%"=="--help" goto HELP
if "%COMMAND%"=="-h" goto HELP

echo [ERROR] Unknown command: %COMMAND%
echo.
goto HELP

:BUILD
echo [INFO] Building Docker image '%DOCKER_IMAGE_NAME%:%DOCKER_TAG%'...
docker build -t %DOCKER_IMAGE_NAME%:%DOCKER_TAG% .
if errorlevel 1 (
    echo [ERROR] Failed to build Docker image
    pause
    exit /b 1
)
echo [SUCCESS] Docker image built successfully
goto END

:RUN
echo [INFO] Checking for existing container...
docker ps --filter "name=%DOCKER_CONTAINER_NAME%" --format "{{.Names}}" 2>nul | findstr /R "^%DOCKER_CONTAINER_NAME%$" >nul 2>&1
if not errorlevel 1 (
    echo [WARNING] Container '%DOCKER_CONTAINER_NAME%' is already running
    echo [INFO] Container ID: 
    docker ps --filter "name=%DOCKER_CONTAINER_NAME%" --format "{{.ID}}"
    echo [INFO] To stop it, run: run_docker.bat stop
    goto SHOW_INFO
)

echo [INFO] Building Docker image...
docker build -t %DOCKER_IMAGE_NAME%:%DOCKER_TAG% .
if errorlevel 1 (
    echo [ERROR] Failed to build Docker image
    pause
    exit /b 1
)

echo [INFO] Removing any stopped containers...
docker rm -f %DOCKER_CONTAINER_NAME% >nul 2>&1

echo [INFO] Starting Docker container...
docker run ^
    -d ^
    --name %DOCKER_CONTAINER_NAME% ^
    -p %API_PORT%:8000 ^
    -e PYTHONUNBUFFERED=1 ^
    -e PYTORCH_ENABLE_MPS_FALLBACK=1 ^
    -v pytorch_cache:/root/.cache/torch ^
    -v huggingface_cache:/root/.cache/huggingface ^
    --restart unless-stopped ^
    %DOCKER_IMAGE_NAME%:%DOCKER_TAG%

if errorlevel 1 (
    echo [ERROR] Failed to start Docker container
    pause
    exit /b 1
)

echo [SUCCESS] Docker container started successfully
echo [INFO] Waiting for API to be ready (max 60 seconds)...

setlocal enabledelayedexpansion
set /a attempts=0
:WAIT_LOOP
if %attempts% geq 60 (
    echo [WARNING] API did not respond within timeout period
    echo [INFO] Check container logs with: docker logs %DOCKER_CONTAINER_NAME%
    goto SHOW_INFO
)

timeout /t 1 /nobreak >nul 2>&1

powershell -Command "try { $response = Invoke-WebRequest -Uri '%API_URL%/health' -ErrorAction SilentlyContinue; exit 0 } catch { exit 1 }" >nul 2>&1

if errorlevel 0 (
    echo [SUCCESS] API is ready!
    goto SHOW_INFO
)

set /a attempts=!attempts!+1
echo Attempt !attempts!/60...
goto WAIT_LOOP

:STOP
echo [INFO] Stopping container...
docker stop %DOCKER_CONTAINER_NAME% >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Container is not running
    pause
    exit /b 1
)
echo [SUCCESS] Container stopped successfully
goto END

:RESTART
echo [INFO] Restarting container...
docker restart %DOCKER_CONTAINER_NAME% >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Container is not running
    pause
    exit /b 1
)
echo [SUCCESS] Container restarted successfully
echo [INFO] Waiting for API to be ready...
timeout /t 3 /nobreak >nul 2>&1
goto SHOW_INFO

:LOGS
echo [INFO] Showing container logs (press Ctrl+C to exit)...
docker logs -f %DOCKER_CONTAINER_NAME%
goto END

:CLEAN
echo [INFO] Cleaning up Docker resources...
docker rm -f %DOCKER_CONTAINER_NAME% >nul 2>&1
docker rmi %DOCKER_IMAGE_NAME%:%DOCKER_TAG% >nul 2>&1
echo [SUCCESS] Cleanup completed
goto END

:HELP
echo Usage: run_docker.bat [COMMAND]
echo.
echo Commands:
echo   build       Build the Docker image only
echo   run         Build and run the Docker container (default)
echo   stop        Stop the running container
echo   restart     Restart the container
echo   logs        Show container logs
echo   clean       Remove container and image
echo   help        Show this help message
echo.
goto END

:SHOW_INFO
echo.
echo ============================================================
echo ChatTTS API Docker Container Information
echo ============================================================
echo.

for /f "tokens=*" %%i in ('docker ps --filter "name=%DOCKER_CONTAINER_NAME%" --format "{{.ID}}" ^| findstr /R "."') do set CONTAINER_ID=%%i

if not defined CONTAINER_ID (
    echo [WARNING] Container not found
    goto END
)

echo Container Name:     %DOCKER_CONTAINER_NAME%
echo Container ID:      %CONTAINER_ID%
echo Image:             %DOCKER_IMAGE_NAME%:%DOCKER_TAG%
echo.
echo API URL:           %API_URL%
echo API Port:          %API_PORT%
echo.
echo Available Endpoints:
echo   GET     %API_URL%/                - Root endpoint
echo   GET     %API_URL%/health          - Health check
echo   POST    %API_URL%/tts             - Text-to-Speech
echo   POST    %API_URL%/tts-batch       - Batch Text-to-Speech
echo   GET     %API_URL%/docs            - Swagger UI
echo   GET     %API_URL%/redoc           - ReDoc documentation
echo.
echo Useful Commands:
echo   View logs:        docker logs -f %DOCKER_CONTAINER_NAME%
echo   Stop container:   docker stop %DOCKER_CONTAINER_NAME%
echo   Remove container: docker rm %DOCKER_CONTAINER_NAME%
echo   Restart:          docker restart %DOCKER_CONTAINER_NAME%
echo.
echo ============================================================
echo.

:END
endlocal
