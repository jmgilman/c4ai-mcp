#!/bin/bash

# =============================================================================
# Crawl4AI MCP Server Startup Script
# =============================================================================
#
# This script manages the Docker container lifecycle for the Crawl4AI MCP server.
# It checks if the container is running, stops it if needed, rebuilds the image,
# and starts the container with proper configuration.
#
# Usage: ./startup.sh [--force-rebuild] [--no-rebuild]
#
# Options:
#   --force-rebuild    Force rebuild even if image exists
#   --no-rebuild       Skip rebuilding the image
#   --help             Show this help message
#
# Requirements:
#   - Docker must be installed and running
#   - .env file must exist in the project root
# =============================================================================

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
CONTAINER_NAME="crawl4ai-mcp"
IMAGE_NAME="mcp/crawl4ai-rag"
PORT=8051
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Parse command line arguments
FORCE_REBUILD=false
NO_REBUILD=false
SHOW_HELP=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --force-rebuild)
            FORCE_REBUILD=true
            shift
            ;;
        --no-rebuild)
            NO_REBUILD=true
            shift
            ;;
        --help)
            SHOW_HELP=true
            shift
            ;;
        *)
            echo -e "${RED}Error: Unknown option $1${NC}"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Show help if requested
if [[ "$SHOW_HELP" == true ]]; then
    head -n 20 "$0" | tail -n +3
    exit 0
fi

# Function to print colored output
print_status() {
    local color=$1
    local message=$2
    echo -e "${color}[$(date '+%Y-%m-%d %H:%M:%S')] ${message}${NC}"
}

# Function to check if Docker is running
check_docker() {
    print_status "$BLUE" "Checking Docker availability..."

    if ! command -v docker &> /dev/null; then
        print_status "$RED" "Error: Docker is not installed or not in PATH"
        exit 1
    fi

    if ! docker info &> /dev/null; then
        print_status "$RED" "Error: Docker is not running. Please start Docker Desktop or the Docker daemon."
        exit 1
    fi

    print_status "$GREEN" "Docker is available and running"
}

# Function to check if .env file exists
check_env_file() {
    print_status "$BLUE" "Checking for .env file..."

    if [[ ! -f "$SCRIPT_DIR/.env" ]]; then
        print_status "$RED" "Error: .env file not found in $SCRIPT_DIR"
        print_status "$YELLOW" "Please create a .env file based on the README.md configuration section"
        exit 1
    fi

    print_status "$GREEN" ".env file found"
}

# Function to check if container is running
check_container_status() {
    print_status "$BLUE" "Checking container status..."

    if docker ps --format "table {{.Names}}" | grep -q "^${CONTAINER_NAME}$"; then
        print_status "$YELLOW" "Container $CONTAINER_NAME is currently running"
        return 0
    elif docker ps -a --format "table {{.Names}}" | grep -q "^${CONTAINER_NAME}$"; then
        print_status "$YELLOW" "Container $CONTAINER_NAME exists but is not running"
        return 1
    else
        print_status "$GREEN" "Container $CONTAINER_NAME does not exist"
        return 2
    fi
}

# Function to stop container
stop_container() {
    print_status "$BLUE" "Stopping container $CONTAINER_NAME..."

    if docker stop "$CONTAINER_NAME" &> /dev/null; then
        print_status "$GREEN" "Container stopped successfully"
    else
        print_status "$RED" "Failed to stop container"
        exit 1
    fi

    # Remove the stopped container
    if docker rm "$CONTAINER_NAME" &> /dev/null; then
        print_status "$GREEN" "Container removed successfully"
    else
        print_status "$YELLOW" "Warning: Failed to remove container (may already be removed)"
    fi
}

# Function to check if image exists
check_image_exists() {
    if docker images --format "table {{.Repository}}:{{.Tag}}" | grep -q "^${IMAGE_NAME}:latest$"; then
        return 0
    else
        return 1
    fi
}

# Function to build Docker image
build_image() {
    print_status "$BLUE" "Building Docker image $IMAGE_NAME..."

    # Check if we should skip rebuild
    if [[ "$NO_REBUILD" == true ]]; then
        if check_image_exists; then
            print_status "$GREEN" "Skipping rebuild - image already exists"
            return 0
        else
            print_status "$YELLOW" "Image does not exist, building anyway..."
        fi
    fi

    # Check if we should force rebuild
    if [[ "$FORCE_REBUILD" == true ]]; then
        print_status "$YELLOW" "Force rebuilding image..."
    elif check_image_exists; then
        print_status "$YELLOW" "Image already exists. Use --force-rebuild to rebuild anyway."
        return 0
    fi

    # Build the image
    if docker build -t "$IMAGE_NAME" --build-arg PORT="$PORT" "$SCRIPT_DIR"; then
        print_status "$GREEN" "Docker image built successfully"
    else
        print_status "$RED" "Failed to build Docker image"
        exit 1
    fi
}

# Function to start container
start_container() {
    print_status "$BLUE" "Starting container $CONTAINER_NAME..."

    # Check if port is already in use
    if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
        print_status "$RED" "Error: Port $PORT is already in use"
        print_status "$YELLOW" "Please stop the service using port $PORT or change the port in the script"
        exit 1
    fi

    # Start the container
    if docker run -d \
        --name "$CONTAINER_NAME" \
        --env-file "$SCRIPT_DIR/.env" \
        -p "$PORT:$PORT" \
        "$IMAGE_NAME"; then
        print_status "$GREEN" "Container started successfully"
    else
        print_status "$RED" "Failed to start container"
        exit 1
    fi
}

# Function to verify container is running
verify_container() {
    print_status "$BLUE" "Verifying container is running..."

    # Wait a moment for container to fully start
    sleep 3

    if docker ps --format "table {{.Names}}" | grep -q "^${CONTAINER_NAME}$"; then
        print_status "$GREEN" "Container is running successfully"

        # Show container logs
        print_status "$BLUE" "Container logs (last 10 lines):"
        docker logs --tail 10 "$CONTAINER_NAME"

        print_status "$GREEN" "MCP server should be available at http://localhost:$PORT"
    else
        print_status "$RED" "Container failed to start"
        print_status "$YELLOW" "Container logs:"
        docker logs "$CONTAINER_NAME" || true
        exit 1
    fi
}

# Main execution
main() {
    print_status "$GREEN" "Starting Crawl4AI MCP Server..."

    # Check prerequisites
    check_docker
    check_env_file

    # Check and handle existing container
    container_status=$(check_container_status)
    case $container_status in
        0)  # Container is running
            print_status "$YELLOW" "Stopping existing container..."
            stop_container
            ;;
        1)  # Container exists but not running
            print_status "$YELLOW" "Removing existing stopped container..."
            docker rm "$CONTAINER_NAME" &> /dev/null || true
            ;;
        2)  # Container doesn't exist
            print_status "$GREEN" "No existing container found"
            ;;
    esac

    # Build image
    build_image

    # Start container
    start_container

    # Verify everything is working
    verify_container

    print_status "$GREEN" "Startup complete! 🚀"
    print_status "$BLUE" "Container name: $CONTAINER_NAME"
    print_status "$BLUE" "Port: $PORT"
    print_status "$BLUE" "To view logs: docker logs -f $CONTAINER_NAME"
    print_status "$BLUE" "To stop: docker stop $CONTAINER_NAME"
}

# Run main function
main "$@"