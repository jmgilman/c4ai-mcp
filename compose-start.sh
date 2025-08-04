#!/bin/bash

# =============================================================================
# Crawl4AI MCP Server + Neo4j Docker Compose Startup Script
# =============================================================================
#
# This script starts the complete stack including both the MCP server and Neo4j.
# It provides a one-command solution for running the full system.
#
# Usage: ./compose-start.sh [--rebuild] [--logs]
#
# Options:
#   --rebuild    Rebuild the MCP server image
#   --logs       Show logs after starting
#   --help       Show this help message
# =============================================================================

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Parse command line arguments
REBUILD=false
SHOW_LOGS=false
SHOW_HELP=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --rebuild)
            REBUILD=true
            shift
            ;;
        --logs)
            SHOW_LOGS=true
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
    head -n 15 "$0" | tail -n +3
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

# Function to check if docker-compose is available
check_docker_compose() {
    print_status "$BLUE" "Checking docker-compose availability..."

    if ! command -v docker-compose &> /dev/null; then
        print_status "$RED" "Error: docker-compose is not installed or not in PATH"
        exit 1
    fi

    print_status "$GREEN" "docker-compose is available"
}

# Function to check if .env file exists
check_env_file() {
    print_status "$BLUE" "Checking for .env file..."

    if [[ ! -f ".env" ]]; then
        print_status "$RED" "Error: .env file not found"
        print_status "$YELLOW" "Please copy env.template to .env and configure it"
        exit 1
    fi

    print_status "$GREEN" ".env file found"
}

# Function to check if docker-compose.yml exists
check_compose_file() {
    print_status "$BLUE" "Checking for docker-compose.yml..."

    if [[ ! -f "docker-compose.yml" ]]; then
        print_status "$RED" "Error: docker-compose.yml not found"
        exit 1
    fi

    print_status "$GREEN" "docker-compose.yml found"
}

# Function to stop existing containers
stop_existing() {
    print_status "$BLUE" "Stopping any existing containers..."

    if docker-compose ps | grep -q "Up"; then
        docker-compose down
        print_status "$GREEN" "Existing containers stopped"
    else
        print_status "$GREEN" "No existing containers found"
    fi
}

# Function to start the stack
start_stack() {
    print_status "$BLUE" "Starting Crawl4AI MCP Server + Neo4j stack..."

    if [[ "$REBUILD" == true ]]; then
        print_status "$YELLOW" "Rebuilding MCP server image..."
        docker-compose up -d --build
    else
        docker-compose up -d
    fi

    print_status "$GREEN" "Stack started successfully"
}

# Function to wait for services to be ready
wait_for_services() {
    print_status "$BLUE" "Waiting for services to be ready..."

    # Wait for Neo4j
    print_status "$BLUE" "Waiting for Neo4j to be ready..."
    timeout=120
    counter=0

    while [[ $counter -lt $timeout ]]; do
        if docker-compose exec -T neo4j cypher-shell -u neo4j -p password "RETURN 1" &> /dev/null; then
            print_status "$GREEN" "Neo4j is ready"
            break
        fi

        sleep 5
        counter=$((counter + 5))
        print_status "$YELLOW" "Waiting for Neo4j... ($counter/$timeout seconds)"
    done

    if [[ $counter -ge $timeout ]]; then
        print_status "$RED" "Neo4j failed to start within $timeout seconds"
        exit 1
    fi

    # Wait for MCP server
    print_status "$BLUE" "Waiting for MCP server to be ready..."
    counter=0

    while [[ $counter -lt $timeout ]]; do
        if curl -f http://localhost:8051/health &> /dev/null 2>&1; then
            print_status "$GREEN" "MCP server is ready"
            break
        fi

        sleep 5
        counter=$((counter + 5))
        print_status "$YELLOW" "Waiting for MCP server... ($counter/$timeout seconds)"
    done

    if [[ $counter -ge $timeout ]]; then
        print_status "$RED" "MCP server failed to start within $timeout seconds"
        exit 1
    fi
}

# Function to show service information
show_info() {
    print_status "$GREEN" "🎉 Stack is running successfully!"
    echo
    print_status "$BLUE" "Service Information:"
    echo "  📊 Neo4j Browser: http://localhost:7474"
    echo "  🔌 Neo4j Bolt: bolt://localhost:7687"
    echo "  🤖 MCP Server: http://localhost:8051"
    echo "  📝 MCP SSE: http://localhost:8051/sse"
    echo
    print_status "$BLUE" "Neo4j Credentials:"
    echo "  Username: neo4j"
    echo "  Password: password"
    echo
    print_status "$BLUE" "Useful Commands:"
    echo "  View logs: just compose-logs"
    echo "  Check status: just compose-status"
    echo "  Stop stack: just compose-down"
    echo "  Restart: just compose-restart"
}

# Main execution
main() {
    print_status "$GREEN" "Starting Crawl4AI MCP Server + Neo4j Stack..."

    # Check prerequisites
    check_docker
    check_docker_compose
    check_env_file
    check_compose_file

    # Stop existing containers
    stop_existing

    # Start the stack
    start_stack

    # Wait for services to be ready
    wait_for_services

    # Show information
    show_info

    # Show logs if requested
    if [[ "$SHOW_LOGS" == true ]]; then
        print_status "$BLUE" "Showing logs (Ctrl+C to exit)..."
        docker-compose logs -f
    fi
}

# Run main function
main "$@"