#!/bin/bash

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DOCKER_IMAGE_NAME="chattts-api"
DOCKER_CONTAINER_NAME="chattts-api-container"
DOCKER_TAG="latest"
API_PORT="8000"
API_URL="http://localhost:${API_PORT}"

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Function to check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    print_success "Docker is installed"
}

# Function to check if container is already running
check_existing_container() {
    if docker ps --filter "name=${DOCKER_CONTAINER_NAME}" --format '{{.Names}}' | grep -q "^${DOCKER_CONTAINER_NAME}$"; then
        print_warning "Container '${DOCKER_CONTAINER_NAME}' is already running"
        return 0
    fi
    return 1
}

# Function to build Docker image
build_image() {
    print_info "Building Docker image '${DOCKER_IMAGE_NAME}:${DOCKER_TAG}'..."
    
    if docker build -t "${DOCKER_IMAGE_NAME}:${DOCKER_TAG}" .; then
        print_success "Docker image built successfully"
    else
        print_error "Failed to build Docker image"
        exit 1
    fi
}

# Function to remove stopped container
cleanup_container() {
    if docker ps -a --filter "name=${DOCKER_CONTAINER_NAME}" --format '{{.Names}}' | grep -q "^${DOCKER_CONTAINER_NAME}$"; then
        print_info "Removing stopped container '${DOCKER_CONTAINER_NAME}'..."
        docker rm -f "${DOCKER_CONTAINER_NAME}" > /dev/null 2>&1 || true
    fi
}

# Function to run Docker container
run_container() {
    print_info "Starting Docker container..."
    
    docker run \
        -d \
        --name "${DOCKER_CONTAINER_NAME}" \
        -p "${API_PORT}:8000" \
        -e PYTHONUNBUFFERED=1 \
        -e PYTORCH_ENABLE_MPS_FALLBACK=1 \
        -v pytorch_cache:/root/.cache/torch \
        -v huggingface_cache:/root/.cache/huggingface \
        --restart unless-stopped \
        "${DOCKER_IMAGE_NAME}:${DOCKER_TAG}"
    
    if [ $? -eq 0 ]; then
        print_success "Docker container started successfully"
    else
        print_error "Failed to start Docker container"
        exit 1
    fi
}

# Function to wait for API to be ready
wait_for_api() {
    print_info "Waiting for API to be ready..."
    
    max_attempts=60
    attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s "${API_URL}/health" > /dev/null 2>&1; then
            print_success "API is ready!"
            return 0
        fi
        
        attempt=$((attempt + 1))
        echo -n "."
        sleep 1
    done
    
    echo ""
    print_warning "API did not respond within timeout period"
    print_info "Check container logs with: docker logs ${DOCKER_CONTAINER_NAME}"
    return 1
}

# Function to display API information
display_info() {
    echo ""
    echo -e "${GREEN}════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}ChatTTS API Docker Container Information${NC}"
    echo -e "${GREEN}════════════════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "Container Name:     ${BLUE}${DOCKER_CONTAINER_NAME}${NC}"
    echo -e "Container ID:       ${BLUE}$(docker ps --filter 'name='${DOCKER_CONTAINER_NAME} --format '{{.ID}}' | cut -c1-12)${NC}"
    echo -e "Image:              ${BLUE}${DOCKER_IMAGE_NAME}:${DOCKER_TAG}${NC}"
    echo ""
    echo -e "API URL:            ${BLUE}${API_URL}${NC}"
    echo -e "API Port:           ${BLUE}${API_PORT}${NC}"
    echo ""
    echo -e "${YELLOW}Available Endpoints:${NC}"
    echo -e "  GET     ${BLUE}${API_URL}/${NC}                   - Root endpoint"
    echo -e "  GET     ${BLUE}${API_URL}/health${NC}            - Health check"
    echo -e "  POST    ${BLUE}${API_URL}/tts${NC}               - Text-to-Speech"
    echo -e "  POST    ${BLUE}${API_URL}/tts-batch${NC}         - Batch Text-to-Speech"
    echo -e "  GET     ${BLUE}${API_URL}/docs${NC}              - Swagger UI (API documentation)"
    echo -e "  GET     ${BLUE}${API_URL}/redoc${NC}             - ReDoc documentation"
    echo ""
    echo -e "${YELLOW}Useful Commands:${NC}"
    echo -e "  View logs:          ${BLUE}docker logs -f ${DOCKER_CONTAINER_NAME}${NC}"
    echo -e "  Stop container:     ${BLUE}docker stop ${DOCKER_CONTAINER_NAME}${NC}"
    echo -e "  Remove container:   ${BLUE}docker rm ${DOCKER_CONTAINER_NAME}${NC}"
    echo -e "  Remove image:       ${BLUE}docker rmi ${DOCKER_IMAGE_NAME}:${DOCKER_TAG}${NC}"
    echo -e "  Restart container:  ${BLUE}docker restart ${DOCKER_CONTAINER_NAME}${NC}"
    echo ""
    echo -e "${YELLOW}Web Testing Interface:${NC}"
    echo -e "  Open browser:       ${BLUE}http://localhost:${API_PORT}${NC}"
    echo ""
    echo -e "${GREEN}════════════════════════════════════════════════════════════${NC}"
    echo ""
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  build       Build the Docker image only"
    echo "  run         Build and run the Docker container"
    echo "  stop        Stop the running container"
    echo "  restart     Restart the container"
    echo "  logs        Show container logs"
    echo "  clean       Remove container and image"
    echo "  help        Show this help message"
    echo ""
    echo "Default action (no options): Build and run the container"
}

# Main script logic
main() {
    # Check if docker-compose is requested
    if [ "$1" = "compose" ]; then
        print_info "Starting with docker-compose..."
        
        if docker-compose up -d; then
            print_success "Started with docker-compose successfully"
            sleep 5
            wait_for_api
            display_info
        else
            print_error "Failed to start with docker-compose"
            exit 1
        fi
        return
    fi
    
    # Handle different commands
    case "${1:-run}" in
        build)
            check_docker
            build_image
            print_success "Docker image built successfully"
            ;;
        run)
            check_docker
            check_existing_container && exit 0
            build_image
            cleanup_container
            run_container
            sleep 5
            wait_for_api && display_info || print_warning "API may take longer to initialize"
            ;;
        stop)
            check_docker
            if docker stop "${DOCKER_CONTAINER_NAME}" 2> /dev/null; then
                print_success "Container stopped successfully"
            else
                print_error "Container is not running"
            fi
            ;;
        restart)
            check_docker
            if docker restart "${DOCKER_CONTAINER_NAME}" 2> /dev/null; then
                print_success "Container restarted successfully"
                sleep 3
                wait_for_api
                display_info
            else
                print_error "Container is not running"
            fi
            ;;
        logs)
            check_docker
            docker logs -f "${DOCKER_CONTAINER_NAME}"
            ;;
        clean)
            check_docker
            print_info "Cleaning up Docker resources..."
            docker rm -f "${DOCKER_CONTAINER_NAME}" 2> /dev/null || true
            docker rmi "${DOCKER_IMAGE_NAME}:${DOCKER_TAG}" 2> /dev/null || true
            print_success "Cleanup completed"
            ;;
        help|--help|-h)
            show_usage
            ;;
        *)
            print_error "Unknown command: $1"
            show_usage
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
