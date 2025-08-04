# Crawl4AI MCP Server Management Commands

# Start the MCP server with Docker container management
start:
	./startup.sh

# Start with force rebuild
start-rebuild:
	./startup.sh --force-rebuild

# Start without rebuilding (faster if image exists)
start-fast:
	./startup.sh --no-rebuild

# Stop the MCP server
stop:
	./stop.sh

# Stop without confirmation
stop-force:
	./stop.sh --force

# Show container status
status:
	docker ps -a --filter "name=crawl4ai-mcp"

# View container logs
logs:
	docker logs -f crawl4ai-mcp

# View recent logs (last 50 lines)
logs-recent:
	docker logs --tail 50 crawl4ai-mcp

# Restart the MCP server (stop then start)
restart:
	./stop.sh --force && ./startup.sh

# Restart without rebuild
restart-fast:
	./stop.sh --force && ./startup.sh --no-rebuild

# Show help for startup script
startup-help:
	./startup.sh --help

# Show help for stop script
stop-help:
	./stop.sh --help

# Build Docker image only
build:
	docker build -t mcp/crawl4ai-rag --build-arg PORT=8051 .

# Clean up Docker resources
clean:
	docker stop crawl4ai-mcp 2>/dev/null || true
	docker rm crawl4ai-mcp 2>/dev/null || true
	docker rmi mcp/crawl4ai-rag 2>/dev/null || true

# Validate setup configuration
validate:
	python validate_setup.py

# Test MCP server functionality
test:
	python test_mcp_simple.py

# Start with docker-compose (includes Neo4j)
compose-up:
	docker-compose up -d

# Start with compose script (includes health checks)
compose-start:
	./compose-start.sh

# Stop docker-compose services
compose-down:
	docker-compose down

# View docker-compose logs
compose-logs:
	docker-compose logs -f

# Restart docker-compose services
compose-restart:
	docker-compose restart

# Show docker-compose status
compose-status:
	docker-compose ps