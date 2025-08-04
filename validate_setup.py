#!/usr/bin/env python3
"""
Crawl4AI MCP Server Setup Validator

This script validates your configuration before starting the server.
Run this to check if everything is set up correctly.
"""

import os
import sys
from pathlib import Path


def print_status(message, status="INFO"):
    """Print a status message with color coding."""
    colors = {
        "SUCCESS": "\033[92m",  # Green
        "ERROR": "\033[91m",  # Red
        "WARNING": "\033[93m",  # Yellow
        "INFO": "\033[94m",  # Blue
    }
    reset = "\033[0m"
    color = colors.get(status, colors["INFO"])
    print(f"{color}[{status}]{reset} {message}")


def check_env_file():
    """Check if .env file exists and load it."""
    env_path = Path(".env")
    if not env_path.exists():
        print_status("❌ .env file not found!", "ERROR")
        print_status("Please copy env.template to .env and configure it", "INFO")
        return False

    print_status("✅ .env file found", "SUCCESS")

    # Load environment variables manually
    try:
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key] = value
    except Exception as e:
        print_status(f"❌ Error loading .env file: {e}", "ERROR")
        return False

    return True


def check_required_vars():
    """Check if all required environment variables are set."""
    required_vars = [
        "OPENAI_API_KEY",
        "OPENROUTER_API_KEY",
        "SUPABASE_URL",
        "SUPABASE_SERVICE_KEY",
    ]

    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
        else:
            # Check if it's not the placeholder value
            value = os.getenv(var)
            if "your_" in value or "placeholder" in value:
                missing_vars.append(f"{var} (still has placeholder value)")

    if missing_vars:
        print_status("❌ Missing or invalid environment variables:", "ERROR")
        for var in missing_vars:
            print_status(f"   - {var}", "ERROR")
        return False

    print_status("✅ All required environment variables are set", "SUCCESS")
    return True


def check_api_keys():
    """Test API keys to make sure they work."""
    print_status("Testing API keys...", "INFO")

    # Test OpenAI API key
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key and not openai_key.startswith("sk-"):
        print_status("❌ OpenAI API key format looks incorrect", "ERROR")
        return False

    # Test OpenRouter API key
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    if openrouter_key and not openrouter_key.startswith("sk-or-"):
        print_status("❌ OpenRouter API key format looks incorrect", "ERROR")
        return False

    print_status("✅ API key formats look correct", "SUCCESS")
    return True


def check_supabase_url():
    """Check if Supabase URL format is correct."""
    supabase_url = os.getenv("SUPABASE_URL")
    if not supabase_url:
        return False

    if not supabase_url.startswith("https://") or not supabase_url.endswith(
        ".supabase.co"
    ):
        print_status("❌ Supabase URL format looks incorrect", "ERROR")
        print_status("Should be: https://your-project-id.supabase.co", "INFO")
        return False

    print_status("✅ Supabase URL format looks correct", "SUCCESS")
    return True


def check_docker():
    """Check if Docker is available."""
    try:
        import subprocess

        result = subprocess.run(["docker", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print_status("✅ Docker is available", "SUCCESS")
            return True
        else:
            print_status("❌ Docker is not available", "ERROR")
            return False
    except FileNotFoundError:
        print_status("❌ Docker is not installed or not in PATH", "ERROR")
        return False


def check_docker_compose():
    """Check if docker-compose is available."""
    try:
        import subprocess

        result = subprocess.run(
            ["docker-compose", "--version"], capture_output=True, text=True
        )
        if result.returncode == 0:
            print_status("✅ docker-compose is available", "SUCCESS")
            return True
        else:
            print_status("❌ docker-compose is not available", "ERROR")
            return False
    except FileNotFoundError:
        print_status("❌ docker-compose is not installed or not in PATH", "ERROR")
        return False


def check_port_availability():
    """Check if port 8051 is available."""
    try:
        import socket

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(("localhost", 8051))
        sock.close()

        if result == 0:
            print_status("⚠️  Port 8051 is already in use", "WARNING")
            print_status("The server might not start properly", "WARNING")
            return False
        else:
            print_status("✅ Port 8051 is available", "SUCCESS")
            return True
    except Exception as e:
        print_status(f"⚠️  Could not check port availability: {e}", "WARNING")
        return True


def check_sql_file():
    """Check if the SQL file exists."""
    sql_path = Path("crawled_pages.sql")
    if not sql_path.exists():
        print_status("❌ crawled_pages.sql not found", "ERROR")
        return False

    print_status("✅ crawled_pages.sql found", "SUCCESS")
    return True


def check_compose_file():
    """Check if docker-compose.yml exists."""
    compose_path = Path("docker-compose.yml")
    if not compose_path.exists():
        print_status("❌ docker-compose.yml not found", "ERROR")
        return False

    print_status("✅ docker-compose.yml found", "SUCCESS")
    return True


def main():
    """Run all validation checks."""
    print_status("🔍 Validating Crawl4AI MCP Server Setup", "INFO")
    print()

    checks = [
        ("Environment file", check_env_file),
        ("Required variables", check_required_vars),
        ("API keys", check_api_keys),
        ("Supabase URL", check_supabase_url),
        ("Docker availability", check_docker),
        ("docker-compose availability", check_docker_compose),
        ("docker-compose.yml", check_compose_file),
        ("Port availability", check_port_availability),
        ("SQL file", check_sql_file),
    ]

    passed = 0
    total = len(checks)

    for name, check_func in checks:
        print_status(f"Checking {name}...", "INFO")
        if check_func():
            passed += 1
        print()

    print_status(f"📊 Validation Results: {passed}/{total} checks passed", "INFO")

    if passed == total:
        print_status(
            "🎉 All checks passed! You're ready to start the server.", "SUCCESS"
        )
        print_status("Run 'just start' to start the server", "INFO")
        return 0
    else:
        print_status("❌ Some checks failed. Please fix the issues above.", "ERROR")
        print_status("See SETUP_GUIDE.md for detailed instructions", "INFO")
        return 1


if __name__ == "__main__":
    sys.exit(main())
