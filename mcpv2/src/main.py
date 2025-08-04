"""
Main entry point for the Crawl4AI MCP Server.

This module provides the application entry point with configuration loading,
server startup, and graceful shutdown handling.
"""

import asyncio
import signal
import sys
from typing import Any

from src.config import load_config
from src.mcp.server import run_server
from src.utils.logging import get_logger, setup_logging


def setup_signal_handlers(server_task: asyncio.Task) -> None:
    """
    Setup signal handlers for graceful shutdown.

    Args:
        server_task: The main server task to cancel on shutdown
    """

    def signal_handler(signum: int, frame: Any) -> None:
        """Handle shutdown signals."""
        logger = get_logger()
        logger.info("Received shutdown signal", signal=signum)
        server_task.cancel()

    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


async def main(config_path: str | None = None) -> None:
    """
    Main application entry point.

    Args:
        config_path: Optional path to configuration file
    """
    # Setup basic logging first
    setup_logging("INFO", json_format=False)
    logger = get_logger()

    try:
        logger.info("Starting Crawl4AI MCP Server")

        # Load configuration
        logger.info("Loading configuration", config_path=config_path)
        config = load_config(config_path)
        logger.info("Configuration loaded successfully")

        # Setup logging with configured level
        setup_logging(config.server.log_level, json_format=True)
        logger = get_logger()

        # Create and run server
        logger.info("Initializing MCP server")
        server_task = asyncio.create_task(run_server(config))

        # Setup signal handlers for graceful shutdown
        setup_signal_handlers(server_task)

        # Wait for server to complete
        await server_task

    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt, shutting down")
    except Exception as e:
        logger.error("Fatal error during startup", error=str(e), exc_info=True)
        sys.exit(1)
    finally:
        logger.info("Crawl4AI MCP Server shutdown complete")


def cli_main() -> None:
    """CLI entry point with argument parsing."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Crawl4AI MCP Server v2",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        "--config", "-c", type=str, help="Path to configuration file (TOML format)"
    )

    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="INFO",
        help="Logging level",
    )

    args = parser.parse_args()

    # Override log level if specified
    if args.log_level:
        setup_logging(args.log_level, json_format=False)

    # Run the main application
    asyncio.run(main(args.config))


if __name__ == "__main__":
    cli_main()
