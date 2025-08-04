#!/bin/bash

# =============================================================================
# Crawl4AI MCP Server Stop Script
# =============================================================================
#
# This script safely stops and removes the Crawl4AI MCP server container.
#
# Usage: ./stop.sh [--force]
#
# Options:
#   --force    Force stop without confirmation
#   --help     Show this help message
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
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Parse command line arguments
FORCE=false
SHOW_HELP=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --force)
            FORCE=true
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

# Function to check if container exists and is running
check_container() {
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

# Function to stop and remove container
stop_container() {
    print_status "$BLUE" "Stopping container $CONTAINER_NAME..."

    # Stop the container
    if docker stop "$CONTAINER_NAME" &> /dev/null; then
        print_status "$GREEN" "Container stopped successfully"
    else
        print_status "$YELLOW" "Container was already stopped or doesn't exist"
    fi

    # Remove the container
    if docker rm "$CONTAINER_NAME" &> /dev/null; then
        print_status "$GREEN" "Container removed successfully"
    else
        print_status "$YELLOW" "Container was already removed or doesn't exist"
    fi
}

# Function to prompt for confirmation
confirm_stop() {
    if [[ "$FORCE" == true ]]; then
        return 0
    fi

    echo -e "${YELLOW}Are you sure you want to stop and remove the $CONTAINER_NAME container? (y/N)${NC}"
    read -r response

    if [[ "$response" =~ ^[Yy]$ ]]; then
        return 0
    else
        print_status "$BLUE" "Operation cancelled"
        exit 0
    fi
}

# Main execution
main() {
    print_status "$GREEN" "Stopping Crawl4AI MCP Server..."

    # Check container status
    container_status=$(check_container)

    case $container_status in
        0)  # Container is running
            confirm_stop
            stop_container
            print_status "$GREEN" "Container stopped and removed successfully"
            ;;
        1)  # Container exists but not running
            confirm_stop
            stop_container
            print_status "$GREEN" "Container removed successfully"
            ;;
        2)  # Container doesn't exist
            print_status "$GREEN" "No container to stop"
            ;;
    esac

    print_status "$GREEN" "Stop operation complete! ✅"
}

# Run main function
main "$@"